import numpy as np
from puissance4.winscore import WinScore
from puissance4.board import Board
from puissance4.history import History
import puissance4.hyperparameters as hp
import time

class Game:
    def __init__(self, player1Controller, player2Controller, showGrid:bool=False):
        #Initialise un plateau
        self.board = Board()

        self.showGrid = showGrid

        #On conserve les controllers des jours
        self.players = [player1Controller, player2Controller]
        self.playersId = [1, -1]
        player1Controller.setPlayerId(1)
        player2Controller.setPlayerId(-1)

        #Détermine que le jeu est terminée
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
            currentPlayer = occ%2
            currentPlayerId = self.playersId[currentPlayer]

            #On détermine les actions possibles
            allowedActions = self.board.getAllowedActions()

            #On récupère l'action choisie par le joueur
            action = self.players[currentPlayer].play(currentBoard=self.board, validActions=allowedActions)

            #On regarde si l'action est possible
            actionAllowed = self.isActionAllowed(player=currentPlayerId, column=action)

            #Mise à jour du board (si action autorisée)
            if actionAllowed:
                self.update(player=currentPlayerId, column=action)

            #Est ce que le jeu est terminé ? (et on a donc un gagnant)
            w = WinScore.getWinner(self.board)

            s1 = WinScore.harmonizedScore(board=self.board, player=1)
            s2 = WinScore.harmonizedScore(board=self.board, player=-1)

            #print(f"J1:{round(s1, 3)}  J2:{round(s2, 3)}")

            #On obtient la récompense suite à l'action
            reward = self.getReward(currentPlayerId=currentPlayerId, winnerPlayerId=w, allowedAction=actionAllowed)

            

            #On donne au joueur la récompense
            self.players[currentPlayer].setReward(reward=reward)

            #On enregistre l'historique
            History.record(target=self.players[currentPlayer].getName(), attribut="score_moyen", value=self.players[currentPlayer].getAvgScore())
            History.record(target=self.players[currentPlayer].getName(), attribut="score", value=self.players[currentPlayer].getLastReward())
            
            #Mise à jour de l'affichage
            if self.showGrid:
                self.board.printBoard(clear=False)


            #Teste si le jeu se termine
            if w == 1 or w == -1:
                History.record("global", "win", w)
                print(f"FIN DU JEU avec un gagnant : joueur {w} !!")
                self.ended = True
                return w
            if self.board.isFull():
                print(f"FIN DU JEU avec une égalité !!")
                History.record("global", "win", 0)
                return 0
            
            #Si action autorisée on passe au joueur suivant
            if actionAllowed:
                occ = occ+1

    def getReward(self, currentPlayerId:int, winnerPlayerId:int, allowedAction:bool):
        if not allowedAction:
            return hp.ENV_REWARD_ACTIONNOTALLOWED
        
        if self.board.isFull():
            return hp.ENV_REWARD_TIDE
        
        if winnerPlayerId == 1:
            return hp.ENV_REWARD_WIN
        elif winnerPlayerId == -1:
            return hp.ENV_REWARD_LOOSE
        
        score = WinScore.harmonizedScore(self.board, player=currentPlayerId, harmonizationMethod="normalizedDifference")
        reward = hp.ENV_REWARD_RANGE_WINSCORE[0] + float(hp.ENV_REWARD_RANGE_WINSCORE[1]-hp.ENV_REWARD_RANGE_WINSCORE[0])*float(score)

        return reward

    #Renvoie si l'action est possible
    def isActionAllowed(self, player:int, column:int)->bool:
        if column >= self.board.getWidth() or column < 0:
            return False
        x, y = self.board.getFreePositionForColumn(x=column)
        if x == -1:
            return False
        return True
    
    #Mise à jour du plateau
    def update(self, player:int, column:int):
        if column >= self.board.getWidth() or column < 0:
            raise Exception(f"Column selected for action is out of bounds ! Player {player} column {column}")
        x, y = self.board.getFreePositionForColumn(x=column)

        if x == -1:
            raise Exception(f"Column selected for action is full ! Player {player} column {column}")
        self.board.update(x=x, y=y, player=player)
        


        

    