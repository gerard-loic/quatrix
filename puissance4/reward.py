from puissance4.board import Board, BoardHistoryStep, WinScore
import puissance4.hyperparameters as hp
from puissance4.log import Log

class RewardCalculator:
    def __init__(self, player, currentBoard:BoardHistoryStep, lastBoard:BoardHistoryStep):
        self.player = player
        self.currentBoard = currentBoard
        self.lastBoard = lastBoard

    def getReward(self):
        #Clas classique, on calcule la récompense avec un tour de retard (appelé player), donc le joueur du tour actuel est != de player
        if self.player is not self.currentBoard.player:

            #Sequences correspondant au board après le tour de player
            seqLastBoard = self.__getSequences(self.lastBoard)
            
            #On regarde si le tour du joueur a courant lui a permis de gagner (et donc récompense très négative pour player)
            r1 = self.__rewardLoss(player=self.player)
            #print(f"Reward loss : {r1}")
            if r1 != 0:
                return r1

            #Si le board est plein, match nul
            r2 = self.__rewardDraw()
            #print(f"Reward draw : {r2}")
            if r2 != 0:
                return r2

            #Récompense pour série de 3 ouverte (c à dire avec un espace libre de chaque côté)
            r3 = self.__reward3SerieOpened(sequences=seqLastBoard)
            #print(f"Reward 3 serie opened : {r3}")

            #Récompense pour série de 3 semi-ouverte (c'est à dire avec un seul espace libre d'un côté ou de l'autre)
            r4 = self.__reward3SerieSemiOpened(sequences=seqLastBoard)
            #print(f"Reward 3 serie semi-opened : {r4}")

            #Récompense pour série de 3 avec un trou
            r4b = self.__reward3SerieHoled(sequences=seqLastBoard)
            #print(f"Reward serie 3 with holes : {r4b}")

            #Récompense pour double menace (2 séries de 3)
            r5 = 0
            if (r3 > hp.ENV_REWARD_3SERIE_OPENED) or (r4 > hp.ENV_REWARD_3SERIE_SEMIOPENED) or (r3 > 0 and r4 > 0):
                r5 = hp.ENV_REWARD_3SERIE_DOUBLEMENACE
            #print(f"Reward 3 serie double menace : {r5}")

            #Récompense pour série de 2 ouverte (c à dire avec un espace libre de chaque côté)
            r6 = self.__reward2SerieOpened(sequences=seqLastBoard)
            #print(f"Reward 2 serie opened : {r6}")

            #Récompense pour série de 2 semi-ouverte (c à dire avec un seul espace libre d'un côté ou de l'autre)
            r7 = self.__reward2SerieSemiOpened(sequences=seqLastBoard)
            #print(f"Reward 2 serie semi-opened : {r7}")

            #Récompense pour série de 2 avec un trou
            r7b = self.__reward2SerieHoled(sequences=seqLastBoard)
            #print(f"Reward serie 2 with holes : {r7b}")

            #Récompense de positionnement
            r8 = self.__rewardPositionnement(sequences=seqLastBoard)
            #print(f"Reward positionnement : {r8}")

            #Récompense pour bloquer une série de 3
            r9 = self.__rewardDefenseSerie3(sequences=seqLastBoard)
            #print(f"Reward defense 3 serie : {r9}")

            #Récompense pour bloquer une série de 2
            r10 = self.__rewardDefenseSerie2(sequences=seqLastBoard)
            #print(f"Reward defense 2 serie : {r10}")

            #Pénalité si l'adversaire a pu faire une série de 3 suite à mon coup
            r11 = self.__rewardOpponentSerie3()
            #print(f"Reward opponent serie 3 : {r11}")

            total = r1+r2+r3+r4+r4b+r5+r6+r7+r7b+r8+r9+r10+r11

            Log.w(f"Total reward player {self.player.getPlayerId()} : {total}", level="NOTICE")

            return total
        else:
            #Cas spécifique : le joueur devant recevoir la récompense est le joueur courant (car la partie s'est terminée)
            w = WinScore.getWinner(board=self.currentBoard.board)
            if w == self.player.getPlayerId():
                Log.w(f"Reward for winning {self.player.getPlayerId()} : {hp.ENV_REWARD_WIN}", level="NOTICE")
                return hp.ENV_REWARD_WIN
            if self.currentBoard.board.isFull():
                Log.w(f"Reward for draw {self.player.getPlayerId()} : {hp.ENV_REWARD_DRAW}", level="NOTICE")
                return hp.ENV_REWARD_DRAW
            
        return 0

            

    def __rewardLoss(self, player):
        seq = self.__getSequences(self.currentBoard)
        
        p1 = 1
        p2 = -1
        if player.getPlayerId() == -1:
            p1 = -1
            p2 = 1

        patternWin = [p1] * 4
        patterLoose = [p2] * 4
        for s in seq:
            if s.containsPattern(pattern=patterLoose, restrictedSequence=True):
                return hp.ENV_REWARD_LOSS
        return 0
    
    def __rewardDraw(self):
        if self.currentBoard.board.isFull():
            return hp.ENV_REWARD_DRAW
        return 0
    
    def __reward3SerieOpened(self, sequences=list):
        t = 0
        p = self.player.getPlayerId()
        pattern = [0, p, p, p, 0]
        for s in sequences:
            if s.containsPattern(pattern=pattern, restrictedSequence=True):
                t = t+hp.ENV_REWARD_3SERIE_OPENED
        return t
    
    def __reward2SerieOpened(self, sequences=list):
        t = 0
        p = self.player.getPlayerId()
        pattern = [0, p, p, 0]
        for s in sequences:
            if s.containsPattern(pattern=pattern, restrictedSequence=True):
                t = t+hp.ENV_REWARD_2SERIE_OPENED
        return t

    def __reward3SerieSemiOpened(self, sequences=list):
        p = self.player.getPlayerId()
        o = self.currentBoard.player.getPlayerId()

        t = 0

        patterns = [
            [None, p, p, p, 0],
            [0, p, p, p, None],
            [o, p, p, p, 0],
            [0, p, p, p, o]
        ]
        for p in patterns:
            for s in sequences:
                if s.containsPattern(pattern=p, restrictedSequence=True):
                    t = t+hp.ENV_REWARD_3SERIE_SEMIOPENED
        return t
    
    def __reward3SerieHoled(self, sequences=list):
        p = self.player.getPlayerId()
        o = self.currentBoard.player.getPlayerId()

        patterns = [
            [p, 0, p, p],
            [p, p, 0, p]
        ]
        for p in patterns:
            for s in sequences:
                if s.containsPattern(pattern=p, restrictedSequence=True):
                    return hp.ENV_REWARD_3SERIE_HOLED
        return 0


    def __reward2SerieSemiOpened(self, sequences=list):
        p = self.player.getPlayerId()
        o = self.currentBoard.player.getPlayerId()

        patterns = [
            [None, p, p, 0],
            [0, p, p, None],
            [o, p, p, 0],
            [0, p, p, o]
        ]
        for p in patterns:
            for s in sequences:
                if s.containsPattern(pattern=p, restrictedSequence=True):
                    return hp.ENV_REWARD_3SERIE_SEMIOPENED
        return 0
    
    def __reward2SerieHoled(self, sequences=list):
        p = self.player.getPlayerId()
        o = self.currentBoard.player.getPlayerId()

        patterns = [
            [0, p, 0, p, 0],
        ]
        for p in patterns:
            for s in sequences:
                if s.containsPattern(pattern=p, restrictedSequence=True):
                    return hp.ENV_REWARD_2SERIE_HOLED
        return 0
    
    def __rewardPositionnement(self, sequences=list):
        t = 0
        if self.lastBoard.x in [2, 4]:
            t = t + hp.ENV_REWARD_POS_LCENTRAL
        elif self.lastBoard.x == 3:
            t = t + hp.ENV_REWARD_POS_CENTRAL

        c = self.lastBoard.board.getColumn(x=self.lastBoard.x)
        nb = 0
        for v in c:
            if v in [1, -1]:
                nb = nb + 1
        if nb >= 5:
            t = t + hp.ENV_REWARD_POS_COLALMOSTFULL
        return t

    def __rewardDefenseSerie3(self, sequences=list):
        t = 0

        p = self.player.getPlayerId()
        o = self.currentBoard.player.getPlayerId()

        t = 0

        patterns = [
            [o, o, o, p],
            [p, o, o, o]
        ]
        for p in patterns:
            for s in sequences:
                if s.containsPattern(pattern=p, restrictedSequence=True):
                    t = t+hp.ENV_REWARD_DEFENSE_3SERIE
        return t
    
    def __rewardDefenseSerie2(self, sequences=list):
        t = 0

        p = self.player.getPlayerId()
        o = self.currentBoard.player.getPlayerId()

        t = 0

        patterns = [
            [p, o, o, 0],
            [p, o, o, None],
            [0, o, o, p],
            [None, o, o, p]
        ]
        for p in patterns:
            for s in sequences:
                if s.containsPattern(pattern=p, restrictedSequence=True):
                    t = t+hp.ENV_REWARD_DEFENSE_2SERIE
        return t
        
    def __rewardOpponentSerie3(self):
        t = 0
        p = self.currentBoard.player.getPlayerId()
        sequences = self.__getSequences(board=self.currentBoard)

        patterns = [
            [0, p, p, p],
            [p, p, p, 0]
        ]
        for p in patterns:
            for s in sequences:
                if s.containsPattern(pattern=p, restrictedSequence=True):
                    t = t+hp.ENV_REWARD_OPPONENT_3SERIE
        return t

    def __getSequences(self, board:BoardHistoryStep):
        d1, d2 = board.board.getDiagonals(x=board.x, y=board.y)

        #Index diagonale
        d1i = board.x - (board.x-board.y)
        if board.y > board.x:
            d1i = board.x

        #Index anti-diagonale
        d2i = board.board.getHeight()-board.y-1
        if d2i > board.x:
            d2i = board.x

        return [
            Sequence(board.board.getLine(y=board.y), x=board.x),
            Sequence(board.board.getColumn(x=board.x), x=board.y),
            Sequence(d1, x=d1i),
            Sequence(d2, x=d2i)
        ]
        

class Sequence:
    def __init__(self, sequence:list, x:int=None):
        self.sequence = sequence
        self.x = x

    def get(self):
        return self.sequence, self.x
    
    def getX(self)->int:
        return self.x
    
    def containsPattern(self, pattern:list, restrictedSequence:bool=False)->bool:
        sequence = self.sequence
        if restrictedSequence:
            start = self.x - (4 - 1)
            end = self.x + (4 - 1)
            if start < 0:
                start = 0
            if end > (len(sequence) - 1):
                end = len(sequence) - 1
            sequence = sequence[start:end]

        #Cas particulier, pattern au début de la séquence
        if pattern[0] == None:
            if pattern[1:] == self.sequence[0:len(pattern[1:])].tolist():
                return True
        elif pattern[len(pattern)-1] == None:
            if pattern[0:len(pattern)-1] == self.sequence[len(self.sequence)-len(pattern[0:len(pattern)-1]):len(self.sequence)].tolist():
                return True
        for i in range(len(self.sequence) - (len(pattern)-1)):
            if self.sequence[i:i+len(pattern)].tolist() == pattern:
                return True
        return False