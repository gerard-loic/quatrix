from puissance4.board import Board
import puissance4.hyperparameters as hp

class WinScore:
    #Calcul d'un score harmonisé
    @staticmethod
    def harmonizedScore(board:Board, player:int=1, harmonizationMethod:str="normalizedDifference")->float:
        scoreJ1 = WinScore(board.getView(player=1))
        s1 = scoreJ1.calcul()

        scoreJ2 = WinScore(board.getView(player=-1))
        s2 = scoreJ2.calcul()

        if player == -1:
            s1t = s2
            s2 = s1
            s1 = s1t
        
        if harmonizationMethod == "normalizedDifference":
            return WinScore.__calculScoreNormalizedDifference(s1, s2)
           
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
    
    @staticmethod
    def __calculScoreNormalizedDifference(scoreJ1:int, scoreJ2:int)->float:
        # Cas où J1 a gagné (score = -1)
        if scoreJ1 == -1:
            return 1.0
        
        # Cas où J2 a gagné (score = -1)
        if scoreJ2 == -1:
            return 0.0
        
        # Cas où les deux scores sont à 0 (début de partie)
        if scoreJ1 + scoreJ2 == 0:
            return 0.5
        
        # Normalisation par différence pour les cas normaux
        scoreHarmoniseJ1 = (scoreJ1 - scoreJ2) / (scoreJ1 + scoreJ2) 
        # Ramené entre 0 et 1
        scoreHarmoniseJ1 = (scoreHarmoniseJ1 + 1) / 2 
        
        return scoreHarmoniseJ1
    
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
            #On calcule le score de chaque sequence et on additionne
            score = score + self.__getSequenceScore(seq=seq)
        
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

    def __getSequenceScore(self, seq:list)->int:
        nbOne = seq.count(1)
        return hp.WINSCORE_WEIGHTS[nbOne]
    
    