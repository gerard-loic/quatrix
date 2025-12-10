from puissance4.players.player import Player
from puissance4.board import Board
import random
import numpy as np

class Dummy1Player(Player):
    def __init__(self, name:str):
        super().__init__(type="Dummy1", name=name)

    def play(self, currentBoard:Board, validActions:list):
        super().play(currentBoard=currentBoard, validActions=validActions)
        if self.getPlayerId() == 1:
            playerId = 1
            oppopentId = -1
        else:
            playerId = -1
            oppopentId = 1

        # 1. Vérifier si on peut gagner immédiatement
        for col in validActions:
            temp_board = self.__simulate_move(currentBoard.board, col, playerId)
            if self.__check_win(temp_board, playerId):
                return col
            
        # 2. Bloquer l'adversaire s'il peut gagner
        for col in validActions:
            temp_board = self.__simulate_move(currentBoard.board, col, oppopentId)
            if self.__check_win(temp_board, oppopentId):
                return col
            
        # 3. Évaluer chaque coup possible
        best_score = -float('inf')
        best_cols = []
        
        for col in validActions:
            temp_board = self.__simulate_move(currentBoard.board, col, playerId)
            score = self.__count_windows(temp_board, playerId)
            
            # Bonus pour jouer au centre
            if col == 3:
                score += 3
            elif col in [2, 4]:
                score += 1
            
            if score > best_score:
                best_score = score
                best_cols = [col]
            elif score == best_score:
                best_cols.append(col)
        
        # Choisir aléatoirement parmi les meilleurs coups
        return np.random.choice(best_cols)


    def __simulate_move(self, board, col, player):
        """Simule un coup sans modifier le plateau original"""
        board_copy = board.copy()
        row = self.__get_next_open_row(board_copy, col)
        if row is not None:
            board_copy[row, col] = player
        return board_copy
    
    def __get_next_open_row(self, board, col):
        """Trouve la ligne la plus basse disponible dans une colonne"""
        for row in range(5, -1, -1):
            if board[row, col] == 0:
                return row
        return None

    def __check_win(self, board, player):
        """Vérifie si un joueur a gagné"""
        # Horizontal
        for row in range(6):
            for col in range(4):
                if all(board[row, col:col+4] == player):
                    return True
        
        # Vertical
        for col in range(7):
            for row in range(3):
                if all(board[row:row+4, col] == player):
                    return True
        
        # Diagonale descendante
        for row in range(3):
            for col in range(4):
                if all(board[row+i, col+i] == player for i in range(4)):
                    return True
        
        # Diagonale montante
        for row in range(3, 6):
            for col in range(4):
                if all(board[row-i, col+i] == player for i in range(4)):
                    return True
        
        return False
    
    def __count_windows(self, board, player, window_length=4):
        """Compte les fenêtres favorables pour un joueur"""
        score = 0
        
        # Horizontal
        for row in range(6):
            for col in range(7 - window_length + 1):
                window = board[row, col:col+window_length]
                score += self.__evaluate_window(window, player)
        
        # Vertical
        for col in range(7):
            for row in range(6 - window_length + 1):
                window = board[row:row+window_length, col]
                score += self.__evaluate_window(window, player)
        
        # Diagonale descendante
        for row in range(6 - window_length + 1):
            for col in range(7 - window_length + 1):
                window = [board[row+i, col+i] for i in range(window_length)]
                score += self.__evaluate_window(window, player)
        
        # Diagonale montante
        for row in range(window_length - 1, 6):
            for col in range(7 - window_length + 1):
                window = [board[row-i, col+i] for i in range(window_length)]
                score += self.__evaluate_window(window, player)
        
        return score
    
    def __evaluate_window(self, window, player):
        """Évalue une fenêtre de 4 cases"""
        score = 0
        window = np.array(window)
        
        opponent = -player
        
        player_count = np.sum(window == player)
        opponent_count = np.sum(window == opponent)
        empty_count = np.sum(window == 0)
        
        # Victoire immédiate
        if player_count == 4:
            score += 100
        # 3 pions alignés avec 1 case vide
        elif player_count == 3 and empty_count == 1:
            score += 5
        # 2 pions alignés avec 2 cases vides
        elif player_count == 2 and empty_count == 2:
            score += 2
        
        # Bloquer l'adversaire
        if opponent_count == 3 and empty_count == 1:
            score -= 4  # Importance de bloquer
        
        return score