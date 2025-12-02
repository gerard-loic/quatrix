import numpy as np
import torch
import copy

class Board:
    def __init__(self, board:list=None):
        if board is None:
            self.board = np.array([
                [0,  0,  0,  0,  0,  0,  0],
                [0,  0,  0,  0,  0,  0,  0],
                [0,  0,  0,  0,  0,  0,  0],
                [0,  0,  0,  0,  0,  0,  0],
                [0,  0,  0,  0,  0,  0,  0],
                [0,  0,  0,  0,  0,  0,  0],
            ])
        else:
            self.board = board

    def __copy__(self):
        """Crée une copie superficielle du Board"""
        # Crée une nouvelle instance avec une copie du numpy array
        new_board = Board(board=self.board.copy())
        return new_board

    def getWidth(self)->int:
        return len(self.board[0])
    
    def getHeight(self)->int:
        return len(self.board)
    
    def getView(self, player:int=1)->list:
        if player == 1:
            return self.board
        elif player == -1:
            tboard = self.board
            tboard = tboard * -1
            return tboard
    
    def getColumn(self, x:int)->list:
        if x >= self.getWidth():
            raise Exception(f"Column {x} is out of bounds !")
        return self.board[:, x]
    
    def isFull(self)->bool:
        for x in range(0, self.getWidth()):
            fx, fy = self.getFreePositionForColumn(x=x)
            if fx != -1:
                return False
        return True
    
    def getAllowedActions(self):
        actions = []
        for x in range(0, self.getWidth()):
            fx, fy = self.getFreePositionForColumn(x=x)
            if fx != -1:
                actions.append(x)
        
        return actions
        
    def getFreePositionForColumn(self, x:int)->tuple[int, int]:
        col = self.getColumn(x)
        for y in range(0, self.getHeight()):
            tile = int(col[y])
            if tile != 0:
                lastY = y - 1
                if lastY < 0:
                    return -1, -1
                else:
                    return x, lastY       
        return x, self.getHeight()-1
    
    def update(self, x:int, y:int, player:int):
        self.board[y][x] = player

    #Encode l'état du board pour le modèle
    #currentPlayer : 1 ou -1
    #Retourne deux canaux, un pour le joueur 1, l'autre pour le joueur -1 avec une grille de dimension 6 lignes sur 7 colonnes
    #Soit un retour de dimension (1, 2, 6, 7). C'est à dire 1 batch de 1 élément, de dimension 2, avec 6 lignes et 7 colonnes
    def encodeBoard(self, currentPlayer:int):
        """
        Encode l'état de la grille pour le réseau de neurones.
        
        Args:
            board: array 6x7 avec :
                - 1 : jetons du joueur 1
                - -1 : jetons du joueur 2  
                - 0 : cases vides
            current_player: 1 ou -1 (le joueur dont c'est le tour)
            
        Returns: 
            tensor de shape (2, 6, 7) :
            - canal 0 : positions du joueur actuel
            - canal 1 : positions de l'adversaire
        """
        # Canal 1 : positions du joueur actuel
        channel_current = (self.board == currentPlayer).astype(np.float32)
        
        # Canal 2 : positions de l'adversaire
        channel_opponent = (self.board == -currentPlayer).astype(np.float32)
        
        # Stack les 2 canaux
        state = np.stack([channel_current, channel_opponent], axis=0)
        
        return torch.FloatTensor(state)
    
    def printBoard(self, clear:bool=False):
        if clear:
            # Remonte de 6 lignes (nombre de lignes du plateau)
            print('\033[6A', end='')
        else:
            print("///////////////////////////")

        symboles = {0: '-', 1: 'X', -1: 'O'}
        for ligne in self.board:
            print(' '.join(symboles[case] for case in ligne))


class BoardHistory:
    @staticmethod
    def init():
        BoardHistory.steps = []

    @staticmethod
    def push(board:Board):
        BoardHistory.steps.append(copy.copy(board))

    @staticmethod
    def get(index:int)->Board:
        return BoardHistory.steps[index]
    
    @staticmethod
    def count()->int:
        return len(BoardHistory.steps)