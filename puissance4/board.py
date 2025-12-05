import numpy as np
import torch
import copy

class Board:
    def __init__(self, board:list=None, initial:bool=False):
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
        if initial:
            BoardHistory.push(board=self)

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
    
    def getLine(self, y:int)->list:
        if y >= self.getHeight():
            raise Exception(f"Line {y} is out of bounds !")
        return self.board[y, :]
    
    def getDiagonals(self, x:int, y:int)->tuple:
        
        diag = []
        # On remonte jusqu'au début de la diagonale
        r, c = y, x
        while r > 0 and c > 0:
            r -= 1
            c -= 1
        # On descend la diagonale
        while r < self.getHeight() and c < self.getWidth():
            diag.append(self.board[r, c])
            r += 1
            c += 1
        diagonale = np.array(diag)
        
        # 4. Anti-diagonale (/) - monte de gauche à droite
        anti_diag = []
        # On descend jusqu'au début de l'anti-diagonale
        r, c = y, x
        while r < self.getHeight() - 1 and c > 0:
            r += 1
            c -= 1
        # On monte l'anti-diagonale
        while r >= 0 and c < self.getWidth():
            anti_diag.append(self.board[r, c])
            r -= 1
            c += 1
        anti_diagonale = np.array(anti_diag)

        return diagonale, anti_diagonale
    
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
    
    def update(self, x:int, y:int, player, opponent):
        self.board[y][x] = player.getPlayerId()
        BoardHistory.push(
            board=self,
            player=player, 
            opponent=opponent,
            x=x, 
            y=y
        )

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


class BoardHistoryStep:
    def __init__(self, board:Board, player=None, opponent=None, x:int=None, y:int=None):
        self.board = board
        self.player = player
        self.opponent = opponent
        self.x = x
        self.y = y

class BoardHistory:
    @staticmethod
    def init():
        BoardHistory.steps = []

    @staticmethod
    def push(board:Board, player=None, opponent=None, x:int=None, y:int=None):
        BoardHistory.steps.append(BoardHistoryStep(copy.copy(board), player, opponent, x, y))

    @staticmethod
    def get(index:int)->Board:
        return BoardHistory.steps[index]
    
    @staticmethod
    def count()->int:
        return len(BoardHistory.steps)
    
    
class WinScore:
    #Détermination si J1 ou J2 sont winner (retourne 1 si J1, -1 si J2, 0 si pas de gagnant)
    @staticmethod
    def getWinner(board: Board)->int:
        scoreJ1 = WinScore(board.getView(player=1))
        s1 = scoreJ1.calcul()

        scoreJ2 = WinScore(board.getView(player=-1))
        s2 = scoreJ2.calcul()
        
        if s1 == -1:
            return 1
        elif s2 == -1:
            return -1
        else:
            return 0
    
    
    ##Méthodes principales de classe
    ##----------------------------------------------------------------------------

    def __init__(self, board:list):
        self.board = board
    
    #Calcule le score
    #Retourne -1 si winner (4 alignées)
    def calcul(self):

        #On récupère toutes les séquences
        sequences = self.__getAllSequences()

        score = 0
        for seq in sequences:
            #On vérifie si winner
            winner = self.__isWinner(seq=seq)
            if winner:
                return -1
        
        return score
    
    def getWidth(self)->int:
        return len(self.board[0])
    
    def getHeight(self)->int:
        return len(self.board)


    ##Récupération des séquences
    ##----------------------------------------------------------------------------

    def __getAllSequences(self)->list:
        seq = []

        #On récupère les séquences dans les différents sens
        seq = seq + self.__getHorizontalSequences()
        seq = seq + self.__getVerticalSequences()
        seq = seq + self.__getDiagonalSequences()
        seq = seq + self.__getAntiDiagonalSequences()

        #On ne garde que les séquences dont la taille est >= 4
        seq = self.__filterSequences(seq)

        return seq

    #Sequences horizontales (lignes)
    def __getHorizontalSequences(self)->list:
        seq = []
        sub= []
        started = False
        for y in range(0, self.getHeight()):
            for x in range(0, self.getWidth()):
                tile = int(self.board[y][x])
                seq, sub, started = self.__subSequenceDetermination(seq, sub, started, tile)
            seq, sub, started = self.__closeSubSequence(seq, sub, started)
        
        return seq
    
    #Sequences verticales (colonnes)
    def __getVerticalSequences(self)->list:
        seq = []
        sub = []
        started = False
        for x in range(0, self.getWidth()):
            for y in range(0, self.getHeight()):
                tile = int(self.board[y][x])
                seq, sub, started = self.__subSequenceDetermination(seq, sub, started, tile)
            seq, sub, started = self.__closeSubSequence(seq, sub, started)
        
        return seq

    #Sequences diagonales (partant du haut et descendant vers la gauche)
    def __getDiagonalSequences(self)->list:
        seq = []
        sub = []
        started = False

        vx = -1
        vy = 1

        #On récupère celles qui partent de la ligne du haut
        for x in range(0, self.getWidth()):
            cx = x
            cy = 0

            while cx >= 0 and cy < self.getHeight():
                tile = int(self.board[cy][cx])
                seq, sub, started = self.__subSequenceDetermination(seq, sub, started, tile)
                cx = cx + vx
                cy = cy + vy
            seq, sub, started = self.__closeSubSequence(seq, sub, started)

        #Puis celles partant du bord droit
        for y in range(1, self.getHeight()):
            cx = self.getWidth()-1
            cy = y

            while cx >= 0 and cy < self.getHeight():
                tile = int(self.board[cy][cx])
                seq, sub, started = self.__subSequenceDetermination(seq, sub, started, tile)
                cx = cx + vx
                cy = cy + vy
            seq, sub, started = self.__closeSubSequence(seq, sub, started)
        
        return seq
    
    #Sequences diagonales (partant du haut et descendant vers la droite)
    def __getAntiDiagonalSequences(self)->list:
        seq = []
        sub = []
        started = False

        vx = 1
        vy = 1

        #On récupère celles qui partent de la ligne du haut
        for x in range(0, self.getWidth()):
            cx = x
            cy = 0

            while cx < self.getWidth() and cy < self.getHeight():
                tile = int(self.board[cy][cx])
                seq, sub, started = self.__subSequenceDetermination(seq, sub, started, tile)
                cx = cx + vx
                cy = cy + vy
            seq, sub, started = self.__closeSubSequence(seq, sub, started)

        #Puis celles partant du bord gauche
        for y in range(1, self.getHeight()):
            cx = 0
            cy = y

            while cx >= 0 and cy < self.getHeight():
                tile = int(self.board[cy][cx])
                seq, sub, started = self.__subSequenceDetermination(seq, sub, started, tile)
                cx = cx + vx
                cy = cy + vy
            seq, sub, started = self.__closeSubSequence(seq, sub, started)
        
        return seq
            

    def __subSequenceDetermination(self, seq:list, sub:list, started:bool, tile:int)->tuple[list, list, bool, int]:
        if started:
            if tile == 0 or tile == 1:
                sub.append(tile)
            elif tile == -1:
                seq.append(sub)
                sub = []
                started = False
        else:
            if tile == 0 or tile == 1:
                started = True
                sub.append(tile)
        
        return seq, sub, started
    
    def __closeSubSequence(self, seq:list, sub:list, started:bool)->tuple[list, list, bool]:
        seq.append(sub)
        sub = []
        started = False
        
        return seq, sub, started
    
    #Ne conserver que les séquences dont la taille est égale ou supérieure à 4 (les autres sont ininteressantes)
    def __filterSequences(self, seq:list)->list:
        retSeq = []
        for s in seq:
            if len(s) >= 4:
                retSeq.append(s)

        return retSeq
    
    ##Calcul de score
    ##----------------------------------------------------------------------------

    def __isWinner(self, seq:list)->bool:
        nbOne = max(len(s) for s in ''.join(map(str, seq)).split('0'))
        if nbOne >= 4:
            return True
        return False


    