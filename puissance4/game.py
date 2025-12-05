import numpy as np
from puissance4.board import Board, BoardHistory, WinScore
from puissance4.history import History
import puissance4.hyperparameters as hp
from puissance4.transition import TransitionStacker
from puissance4.reward import RewardCalculator

import time

class Game:
    def __init__(self, player1Controller, player2Controller, showGrid:bool=False):
        #Initialise un plateau
        BoardHistory.init()
        self.board = Board(initial=True)
        
        #Paramètre d'affichage de la grille dans le console ou pas
        self.showGrid = showGrid

        #On initialise le gestionnaire d'historisation des transitions
        TransitionStacker.init()

        #On conserve les controllers des joueurs
        self.players = [player1Controller, player2Controller]
        self.playersId = [1, -1]
        player1Controller.setPlayerId(1)
        player2Controller.setPlayerId(-1)

        #Détermine que le jeu est terminée ou non
        self.ended = False


    #Démarre le jeu Premier joueur (1 ou -1) (retourne 1, -1 ou 0 en fonction du résultat de la partie)
    def start(self, firstPlayer:int=1)->int:
        
        #On affiche la grille initiale
        if self.showGrid:
            self.board.printBoard(clear=False)

        #On boucle sur les joueurs tant que le jeu n'est pas terminé
        occ = 0
        while(self.ended is False):
            #Index du joueur actuel
            playerIndex = occ%2
            opponentIndex = (occ+1)%2
            playerId = self.playersId[playerIndex]
            opponentId = self.playersId[playerIndex]

            print(f"Tour {(occ+1)} joueur {playerId}")
            w = self.__playerTurn(
                player=self.players[playerIndex],
                playerId=playerId,
                opponentId=opponentId,
                opponent=self.players[opponentIndex],
                round=(occ+1)
            )

            occ = occ+1
        return w

    def __playerTurn(self, playerId, opponentId, player, opponent, round:int):
        actionAllowed = False

        while not actionAllowed:

            #On détermine les actions possibles
            allowedActions = self.board.getAllowedActions()

            #On récupère l'action choisie par le joueur
            action = player.play(currentBoard=self.board, validActions=allowedActions)

            #On regarde si l'action est possible
            actionAllowed = self.isActionAllowed(player=playerId, column=action)

            if not actionAllowed:
                continue

            #Mise à jour du board
            self.update(player=player, opponent=opponent, column=action)

            #Est ce que le jeu est terminé ? (et on a donc un gagnant)
            w = WinScore.getWinner(self.board)

            #On calcule la récompense du joueur (seulement si on a au moins 3 historiques)
            if BoardHistory.count() >= 3:
                r = RewardCalculator(
                    player=opponent,
                    currentBoard=BoardHistory.get(-1),
                    lastBoard=BoardHistory.get(-2)
                )
                reward = r.getReward()
                opponent.setReward(reward=reward)

                #On enregistre l'historique
                History.record(target=opponent.getName(), attribut="score_moyen", value=opponent.getAvgScore())
                print(f"Reward joueur {opponent.getPlayerId()} : {reward} : {opponent.getLastReward()}")
                History.record(target=opponent.getName(), attribut="score", value=opponent.getLastReward())
            
            #Mise à jour de l'affichage
            if self.showGrid:
                self.board.printBoard(clear=False)

            #Teste si le jeu se termine
            if w == 1 or w == -1:
                History.record("global", "win", w)
                wins = History.getRecords(target="global", attribut="win", limit=10)
                moyenne = sum(wins)/len(wins)
                History.record("global", "win_avg", moyenne)
                print(f"FIN DU JEU avec un gagnant : joueur {w} !!")

                #On enregistre le score POUR LE JOUEUR COURANT
                r = RewardCalculator(
                    player=player,
                    currentBoard=BoardHistory.get(-1),
                    lastBoard=BoardHistory.get(-2)
                )
                reward = r.getReward()
                player.setReward(reward=reward)

                #On enregistre le score pour le joueur courant (sinon pas de score enregistré)
                History.record(target=player.getName(), attribut="score_moyen", value=player.getAvgScore())
                History.record(target=player.getName(), attribut="score", value=player.getLastReward())

                self.ended = True
                return w
            if self.board.isFull():
                print(f"FIN DU JEU avec une égalité !!")
                History.record("global", "win", 0)
                wins = History.getRecords(target="global", attribut="win", limit=10)
                moyenne = sum(wins)/len(wins)
                History.record("global", "win_avg", moyenne)

                #On enregistre le score POUR LE JOUEUR COURANT
                r = RewardCalculator(
                    player=player,
                    currentBoard=BoardHistory.get(-1),
                    lastBoard=BoardHistory.get(-2)
                )
                reward = r.getReward()
                player.setReward(reward=reward)

                #On enregistre le score pour le joueur courant (sinon pas de score enregistré)
                History.record(target=player.getName(), attribut="score_moyen", value=player.getAvgScore())
                History.record(target=player.getName(), attribut="score", value=player.getLastReward())

                self.ended = True
                return 0
            
        return None


    #Renvoie si l'action est possible
    def isActionAllowed(self, player:int, column:int)->bool:
        if column >= self.board.getWidth() or column < 0:
            return False
        x, y = self.board.getFreePositionForColumn(x=column)
        if x == -1:
            return False
        return True
    
    #Mise à jour du plateau
    def update(self, player, opponent, column:int):
        if column >= self.board.getWidth() or column < 0:
            raise Exception(f"Column selected for action is out of bounds ! Player {player} column {column}")
        x, y = self.board.getFreePositionForColumn(x=column)

        if x == -1:
            raise Exception(f"Column selected for action is full ! Player {player} column {column}")
        self.board.update(x=x, y=y, player=player, opponent=opponent)
        


        

    