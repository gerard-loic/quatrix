import torch
import torch.nn as nn
import torch.nn.functional as F
import torch.optim as optim
from torch.autograd import Variable
import puissance4.hyperparameters as hp
from puissance4.players.player import Player
from puissance4.board import Board, BoardHistory
import random
import os
from puissance4.transition import Transition, TransitionStacker
from puissance4.log import Log
from puissance4.history import History
from puissance4.models import ModelConfig
import numpy as np
from puissance4.smartstopper import SmartStopper

#Format d'un état
#Représenté par 2 canaux
#canal 0 : grille du joueur 1, de dimension 6x7 c'est à dire 6 lignes et 7 colonnes
#canal 1 : grille du joueur 2, de dimension 6x7 c'est à dire 6 lignes et 7 colonnes
#Soit une dimension (2, 6, 7)

#Format d'une transition
#(last_state, new_state, last_action, last_reward)
#last_state : dernier état dans lequel on était avant
#new_state : nouvel état après l'action
#last_action : dernière action prise
#last_reward : dernière récompense obtenue

#Configuration


class PrioritizedReplayMemory:
    def __init__(self, modelConfig:ModelConfig, alpha=0.6):
        self.config = modelConfig
        self.memory = []
        self.priorities = []
        self.alpha = alpha  # Contrôle l'importance de la priorité
        
    def push(self, event, td_error=None):
        """
        td_error : erreur TD pour cette transition
        Les transitions avec erreur élevée sont plus importantes
        """
        max_priority = max(self.priorities) if self.priorities else 1.0
        
        self.memory.append(event)
        self.priorities.append(max_priority if td_error is None else abs(td_error))
        
        if len(self.memory) > self.config.REPLAYMEMORY_CAPACITY:
            del self.memory[0]
            del self.priorities[0]
    
    def sample(self, batch_size: int):
        """Échantillonne selon les priorités"""
        priorities = np.array(self.priorities)
        probabilities = priorities ** self.alpha
        probabilities /= probabilities.sum()
        
        indices = np.random.choice(
            len(self.memory), 
            batch_size, 
            p=probabilities,
            replace=False
        )
        
        samples = [self.memory[i] for i in indices]
        
        # Comme avant : transformer en tenseurs
        batch_state = torch.stack([s[0] for s in samples])
        batch_next_state = torch.stack([s[1] for s in samples])
        batch_action = torch.cat([s[2] for s in samples]).long()
        batch_reward = torch.cat([s[3] for s in samples]).float()
        
        return batch_state, batch_next_state, batch_action, batch_reward, indices
    
    def update_priorities(self, indices, td_errors):
        """Met à jour les priorités après apprentissage"""
        for idx, error in zip(indices, td_errors):
            self.priorities[idx] = abs(error) + 1e-5  # Évite priorité nulle

# Implementing Experience Replay
# Pour palier le problème des événements rares
class ReplayMemory:
    def __init__(self, modelConfig:ModelConfig):
        #On conserve la configuration
        self.config = modelConfig

        #on initialise la mémoire
        self.memory = []

    #Ajouter une "transition" d'un état s1 vers 2 avec l'action effectuée
    def push(self, event):
        #On ajoute à la mémoire
        self.memory.append(event)

        #Si on dépasse la capacité, on supprime une ligne
        if len(self.memory) > self.config.REPLAYMEMORY_CAPACITY:
            del self.memory[0]

    #Récupérer des anciennes expériences au hasard
    #cette fonction prend un batch aléatoire d'expériences et les réorganise pour 
    # que toutes les states soient ensemble, toutes les actions ensemble, etc., 
    # sous forme de tensors PyTorch prêts pour l'entraînement.
    def sample(self, batch_size: int):
        """
        Échantillonne un batch aléatoire d'expériences de la mémoire.
        Retourne des tenseurs organisés par type (states, actions, rewards).
        """
        samples = random.sample(self.memory, batch_size)
        
        # Séparer les composants
        batch_state = []
        batch_next_state = []
        batch_action = []
        batch_reward = []
        
        for state, next_state, action, reward in samples:
            batch_state.append(state)
            batch_next_state.append(next_state)
            batch_action.append(action)
            batch_reward.append(reward)
        
        # Empiler correctement sur la dimension batch (dim=0)
        # Pour les états : (2,6,7) → (batch, 2, 6, 7)
        batch_state = torch.stack(batch_state, dim=0)
        batch_next_state = torch.stack(batch_next_state, dim=0)
        
        # Pour actions et rewards : déjà de shape (1,) → (batch,)
        # ✅ S'assurer que les actions sont en int64
        batch_action = torch.cat(batch_action, dim=0).long()
        
        # ✅ S'assurer que les rewards sont en float
        batch_reward = torch.cat(batch_reward, dim=0).float()
        
        return batch_state, batch_next_state, batch_action, batch_reward
    


# Implementing Deep Q Learning
#Fonctions :
#select_action : sélectionner la bonne action à chaque fois
#learn : apprentissage à partir des expériences passées
#update : mettre à jour l'environnement et l'IA
#score : mesure l'amélioration ou pas
#save : sauvegarder le modèle
#load : rechercher le modèle
class Dqn:
    #Constructeur
    def __init__(self, modelConfig:ModelConfig, name:str, modelClass):
        #On conserve la configuration
        self.config = modelConfig
        self.name = name
        
        # Epsilon pour epsilon-greedy
        self.epsilon = self.config.EPSILON_START
        self.epsilon_min = self.config.EPSILON_END
        self.epsilon_decay = self.config.EPSILON_DECAY

        #Paramètre gamma de l'équation de Belman
        self.gamma = self.config.GAMMA

        #Fenêtre sur les N dernières récompenses que l'IA a eu (permet de calculer un score sur les N dernières)
        self.reward_window = []

        #Créé le modèle
        self.model = modelClass(config=modelConfig)

        self.epoch = 0

        #Target Network
        if self.config.TARGET_NETWORK_USE:
            Log.w("Use target network : Y")
            self.target_model = modelClass(config=modelConfig) # ✅ Réseau cible
            self.target_model.load_state_dict(self.model.state_dict())
            self.target_model.eval()  # Mode évaluation
            self.update_target_every = self.config.TARGET_NETWORK_FREQ  # Mise à jour tous les 1000 steps
            self.steps = 0

        #Experience replay
        #self.memory = ReplayMemory(modelConfig=self.config)
        self.memory = PrioritizedReplayMemory(modelConfig=self.config, alpha=0.6)

        #Optimizer : ici Adam avec une learning rate = 0.001 et les paramètres du réseau de neurones (la structure)
        self.optimizer = optim.Adam(self.model.parameters(), lr=self.config.LEARNING_RATE)
        
        #Mise en place d'un mécanisme d'évolution de la learning rate
        self.scheduler = optim.lr_scheduler.StepLR(
            self.optimizer, 
            step_size=self.config.LEARNING_RATE_STEP,  # Réduit la LR tous les N updates
            gamma=self.config.LEARNING_RATE_GAMMA        # Multiplie LR par gamma
        )

        self.last_state = None  # Au lieu de zeros
        self.first_update = True

        self.last_action = 0

    #Argument
    #state : état courant
    def select_action(self, state, valid_actions=None):
        if self.config.EPSILON_ENABLED:
            """
            Sélectionne une action via epsilon-greedy.
            - Avec probabilité epsilon : exploration (action aléatoire)
            - Avec probabilité 1-epsilon : exploitation (meilleure Q-value)
            """
            
            # Ajouter dimension batch si nécessaire
            if state.dim() == 3:
                state = state.unsqueeze(0)
            
            # EXPLORATION : action aléatoire
            if random.random() < self.epsilon:
                if valid_actions is not None:
                    return random.choice(valid_actions)
                else:
                    return random.randint(0, hp.NBACTIONS - 1)
            
            # EXPLOITATION : meilleure action
            with torch.no_grad():
                q_values = self.model(state)
                
                # Masquer les actions invalides
                if valid_actions is not None:
                    mask = torch.full_like(q_values, float('-inf'))
                    mask[0, valid_actions] = 0
                    q_values = q_values + mask
                
                # Choisir l'action avec la meilleure Q-value
                action = q_values.argmax(dim=1)
            
            return action.item()
        else:
            """
            Sélectionne une action via softmax sur les Q-values.
            Température: faible = exploitation, élevée = exploration
            valid_actions: liste des actions autorisées (ex: [0,1,2,4,6] si colonne 3 et 5 pleines)
            """

            # Ajouter dimension batch si nécessaire
            if state.dim() == 3:
                state = state.unsqueeze(0)

            with torch.no_grad():
                #Ici self.model retourne 7 valeurs, c'est à dire Q1,Q2,Q3,Q4,Q5,Q6 et Q7
                q_values = self.model(state)

                #✅ MASQUER LES ACTIONS INVALIDES
                if valid_actions is not None:
                    # Créer un masque avec -inf pour les actions invalides
                    mask = torch.full_like(q_values, float('-inf'))
                    mask[0, valid_actions] = 0
                    q_values = q_values + mask
                    
                # Division par température (pas multiplication!)
                probs = F.softmax(q_values / self.config.TEMPERATURE, dim=1)
                action = probs.multinomial(num_samples=1)
            
            return action.item()

    
    
    #Entraînement du réseau de neurones
    #Arguments
    #batch_state : état 0
    #batch_next_state : état apres
    #batch_reward  recompense
    #batch_action action
    def learn(self, batch_state, batch_next_state, batch_reward, batch_action, indices=None):
        batch_action = batch_action.long()
        batch_reward = batch_reward.float()
        
        # Calcul des Q-values actuelles
        outputs = self.model(batch_state).gather(1, batch_action.unsqueeze(1)).squeeze(1) #retirer une dimension. Sert à avoir la sortie, cad valeur Q sélectionnée
        
        # Calcul des Q-values futures (max)
        with torch.no_grad():  # ✅ Ajout explicite pour clarté
            if self.config.TARGET_NETWORK_USE:
                #next_outputs = self.target_model(batch_next_state).max(1)[0]  # ✅ Target network
                # ✅ DOUBLE DQN : sélection avec model, évaluation avec target
                next_actions = self.model(batch_next_state).max(1)[1]  # Meilleures actions selon model
                next_outputs = self.target_model(batch_next_state).gather(1, next_actions.unsqueeze(1)).squeeze(1)  
            else:
                next_outputs = self.model(batch_next_state).max(1)[0]

        # Equation de Bellman
        target = self.gamma * next_outputs + batch_reward

        #Fonction de perte (L1)
        td_loss = F.smooth_l1_loss(outputs, target)

        # ✅ Calculer l'erreur TD pour chaque transition
        with torch.no_grad():
            td_errors = (outputs - target).abs()
        
        # ✅ Mettre à jour les priorités
        if indices is not None and hasattr(self.memory, 'update_priorities'):
            self.memory.update_priorities(indices, td_errors.cpu().numpy())


        #Utilisation de l'optimizer (initialisation ici, pour éviter de réutiliser un gradient)
        self.optimizer.zero_grad()

        #Retro-propagation dans le réseau de neurone
        td_loss.backward()

        #Enregistrement et mise à jour des poids
        self.optimizer.step()

        #Mise à jour learning rate
        self.scheduler.step()

        if self.config.TARGET_NETWORK_USE:
            # ✅ Mise à jour périodique du target network
            self.steps += 1
            if self.steps % self.update_target_every == 0:
                self.target_model.load_state_dict(self.model.state_dict())
        
        #Enregistrement de la loss
        History.record(target=self.name, attribut="loss", value=td_loss.item())
        all = History.getRecords(target=self.name, attribut="loss", limit=hp.GRAPH_LOSSAVG_NB)
        moyenne = sum(all)/len(all)
        History.record(target=self.name, attribut="loss_avg", value=moyenne)



    def startUpdate(self, currentState, valid_actions=None):
        """
        newState : doit être un tensor de shape (2, 6, 7) déjà encodé
        """
        
        if self.first_update:
            # Premier coup : juste initialiser
            self.first_update = False
            # Assurer format (2, 6, 7)
            if currentState.dim() == 4:
                currentState = currentState.squeeze(0)
            
            action = self.select_action(currentState.unsqueeze(0), valid_actions=valid_actions)  # Ajoute batch pour select
            self.last_action = action
            self.last_state = currentState  # Stocke sans batch

            return action

        # Convertir si nécessaire
        if not isinstance(currentState, torch.Tensor):
            currentState = torch.FloatTensor(currentState)

        # Assurer format (2, 6, 7) sans batch
        if currentState.dim() == 4:
            currentState = currentState.squeeze(0)  

        
        """
        self.memory.push((
            self.last_state,  # Déjà (2,6,7)
            new_state,        # (2,6,7)
            torch.LongTensor([int(self.last_action)]),
            torch.Tensor([reward])
        ))
        """
        
        # Sélectionner prochaine action (ajouter batch temporairement)
        action = self.select_action(currentState.unsqueeze(0), valid_actions=valid_actions)
        
        # Mettre à jour état interne (sans batch)
        self.last_action = action
        self.last_state = currentState
        
        """
        self.last_reward = reward
        
        # Fenêtre de scores
        self.reward_window.append(reward)
        if len(self.reward_window) > self.config.MEMORY_REWARDS_CAPACITY:
            del self.reward_window[0]
        
        """
        
        return action
    
    def finishUpdate(self, newState):
        
        # Convertir si nécessaire
        if not isinstance(newState, torch.Tensor):
            newState = torch.FloatTensor(newState)

        # Assurer format (2, 6, 7) sans batch
        if newState.dim() == 4:
            newState = newState.squeeze(0)  

        # On met la transition en attente (stack)
        TransitionStacker.stack(
            target=self.name,
            state=self.last_state,
            action=self.last_action,
            nextState=newState
        )

            

    #Enregistrer la récompense de l'action
    def setRewardForLastAction(self, reward:float):
        self.epoch = self.epoch+1
        #On récupère la transition
        transition = TransitionStacker.unpile(target=self.name, reward=reward)

        state, next_state, action, reward = transition.getTuple()
        
        #On l'enregistre dans la mémoire
        self.memory.push(transition.getTuple(), td_error=None)

        #On ajoute à la fenêtre de score
        self.reward_window.append(float(reward))
        if len(self.reward_window) > self.config.MEMORY_REWARDS_CAPACITY:
            del self.reward_window[0]

        # ✅ Décroissance d'epsilon après chaque apprentissage
        if self.config.EPSILON_ENABLED:
            self.epsilon = max(self.epsilon_min, self.epsilon * self.epsilon_decay)
            
            # Log pour suivre epsylon
            if len(self.memory.memory) % 100 == 0:
                History.record(target=self.name, attribut="epsilon", value=self.epsilon)
                History.record(target=self.name, attribut="epsilon-epoch", value=self.epoch)

        # Apprendre si assez de mémoire
        if len(self.memory.memory) > self.config.REPLAYMEMORY_NBPLAYED:
            batch_state, batch_next_state, batch_action, batch_reward, indices = \
                self.memory.sample(self.config.REPLAYMEMORY_NBPLAYED)
            
            batch_state, batch_next_state, batch_reward, batch_action
            self.learn(batch_state, batch_next_state, batch_reward, batch_action, indices)
            #self.learn(batch_state, batch_next_state, batch_action, batch_reward)
        else:
            History.record(target=self.name, attribut="loss", value=0)
            History.record(target=self.name, attribut="loss_avg", value=0)

    
    #Permet de calculer le score
    def score(self):
        #ça permet de déterminer si l'IA apprend ou pas
        #On calcule une moyenne sur les N dernières récompenses
        #le +1. permet d'obtenir un nombre à virgule à la fin
        return sum(self.reward_window)/(len(self.reward_window)+1.)
    
    #Permet de sauvegarder le cerveau
    def save(self):
        #state_dict : les poids
        #optimizer : optimiseur
        # nom du fichier, du modèle
        
        torch.save({'state_dict': self.model.state_dict(),
                    'optimizer' : self.optimizer.state_dict(),
                   }, f"{hp.FOLDER_MODELS}{self.config.NAME}.pth")
        
        Log.w(f"Model {self.name} saved under {hp.FOLDER_MODELS}{self.config.NAME}.pth", level="WARNING")
    
    #Permet de charger le cerveau
    def load(self):
        if os.path.isfile(f"{hp.FOLDER_MODELS}{self.config.NAME}.pth"):
            Log.w(f"Loading model from {hp.FOLDER_MODELS}{self.config.NAME}.pth", level="WARNING")
            checkpoint = torch.load(f"{hp.FOLDER_MODELS}{self.config.NAME}.pth")
            self.model.load_state_dict(checkpoint['state_dict'])
            self.optimizer.load_state_dict(checkpoint['optimizer'])
            Log.w("Model loaded !", level="WARNING")
        else:
            Log.w(f"No model found in {hp.FOLDER_MODELS}{self.config.NAME}.pth")

   

#Classe principale
class AiPlayer(Player):
    def __init__(self, name:str, config:ModelConfig, modelClass, train=True):
        super().__init__(type="Ai", name=name)

        #On initialise les paramètres
        self.config = config

        #Si le modèle est entraîné ou pas
        self.train = train

        #On intialise le cerveau
        self.brain = Dqn(modelConfig=self.config, name=name, modelClass=modelClass)

        # ✅ AJOUTER : mécanisme d'arrêt automatique
        self.smart_stopper = SmartStopper(name=name) if train else None

        #Paramètres autosave
        self.autoSaveModel = False
        self.autoSaveStats = False
        self.autoSaveEpochs = 0

        self.gamesCounter = 0
        print("Player v2")
        Log.w(f"AI brain {self.config.NAME} initialized", level="WARNING")

    def should_stop_training(self):
        """
        Vérifie si l'entraînement doit s'arrêter
        Retourne (should_stop, reason)
        """
        if not self.train or self.smart_stopper is None:
            return False, None
        
        return self.smart_stopper.should_stop(
            epoch=self.brain.epoch,
            game_count=self.gamesCounter
        )
    
    def get_training_status(self):
        """Retourne le statut de l'entraînement"""
        if not self.train or self.smart_stopper is None:
            return {}
        
        status = self.smart_stopper.get_status()
        status['games_played'] = self.gamesCounter
        status['current_epsilon'] = self.brain.epsilon
        status['win_rate'] = self.smart_stopper._get_recent_win_rate()
        
        return status

    def play(self, currentBoard:Board, validActions:list):
        super().play(currentBoard=currentBoard, validActions=validActions)
        action = self.brain.startUpdate(
            currentState=currentBoard.encodeBoard(currentPlayer=self.getPlayerId()),
            valid_actions=validActions
        )

        if self.train:
            self.__autoSave()
        
        return action
    
    def afterPlay(self, newBoard):
        if self.train:
            self.currentBoard = newBoard
            self.brain.finishUpdate(newState=newBoard.encodeBoard(currentPlayer=self.getPlayerId()))
    
    def getAvgScore(self):
        if self.train:
            super().getAvgScore()
            score = self.brain.score()
            return score
        else:
            return 0

    def save(self):
        if self.train:
            self.brain.save()

    def load(self):
        self.brain.load()

    def setReward(self, reward:float):
        if self.train:
            super().setReward(reward=reward)
            self.brain.setRewardForLastAction(reward=reward)

    def setAutoSave(self, everyEpochs:int=100):
        if self.train:
            self.autoSaveEpochs = everyEpochs

    def close(self):
        if self.train:
            if self.autoSaveEpochs > 0:
                self.save()
            super().close() 

    def __autoSave(self):
        #Vérifie si on doit faire la sauvegarde
        if self.autoSaveEpochs > 0:
            if self.epoch%self.autoSaveEpochs == 0:
                self.save()

    def shouldUpgradeOpponent(self):
        """Critères pour passer au niveau supérieur"""

        #Au minima N parties
        if self.gamesCounter < 5000:
            return False
        
        #Résultats sur les N dernières parties
        wins = History.getRecords(target=self.name, attribut="win", limit=500)
        losses = History.getRecords(target=self.name, attribut="loss", limit=500)

        if len(wins) < 500:
            return False

        if len(losses) < 500:
            return False
        
        win_rate = sum(wins) / len(wins)
        
        loss_last_200 = losses[-200:]
        loss_prev_200 = losses[-400:-200]
        loss_stable = abs(sum(loss_last_200)/200 - sum(loss_prev_200)/200) < 0.05
        
        return win_rate > 0.70 and loss_stable


    def newGame(self, i):
        super().newGame(i)
        self.gamesCounter = self.gamesCounter+1
