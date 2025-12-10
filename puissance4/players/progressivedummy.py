from puissance4.players.player import Player
from puissance4.board import Board
import random
import numpy as np
from puissance4.log import Log

class ProgressiveDummy(Player):
    """
    Joueur de Puissance 4 avec niveaux de difficulté ajustables.
    
    Niveaux disponibles:
    - 'easy' / 'faible': Joue majoritairement aléatoirement (20% stratégique)
    - 'medium' / 'moyen': Mix entre aléatoire et stratégie (50% stratégique)
    - 'hard' / 'élevé': Joue de manière optimale (100% stratégique)
    """
    
    def __init__(self, name: str, level: str = "medium", adaptativeTrainer=None):
        super().__init__(type="Dummy1", name=name)
        self.level = level.lower()
        self.adaptativeTrainer = adaptativeTrainer
        
        # Configuration des niveaux
        self.level_config = {
            'easy': {
                'strategic_probability': 0.2,  # 20% de coups stratégiques
                'check_win': True,             # Toujours gagner si possible
                'block_opponent': False,       # Ne bloque pas l'adversaire
                'use_heuristic': False,        # N'utilise pas l'heuristique
                'center_bonus': 0,             # Pas de bonus pour le centre
                'randomness': 0.8              # 80% de randomness
            },
            'medium': {
                'strategic_probability': 0.5,  # 50% de coups stratégiques
                'check_win': True,             # Toujours gagner si possible
                'block_opponent': True,        # Bloque l'adversaire
                'use_heuristic': False,        # N'utilise pas l'heuristique complète
                'center_bonus': 1,             # Bonus léger pour le centre
                'randomness': 0.3              # 30% de randomness dans le choix
            },
            'hard': {
                'strategic_probability': 1.0,  # 100% de coups stratégiques
                'check_win': True,             # Toujours gagner si possible
                'block_opponent': True,        # Bloque l'adversaire
                'use_heuristic': True,         # Utilise l'heuristique complète
                'center_bonus': 3,             # Bonus fort pour le centre
                'randomness': 0.0              # Pas de randomness
            }
        }
        
        # Alias français
        if self.level in ['faible', 'facile']:
            self.level = 'easy'
        elif self.level == 'moyen':
            self.level = 'medium'
        elif self.level in ['élevé', 'difficile', 'fort']:
            self.level = 'hard'
        
        if self.level not in self.level_config:
            Log.w(f"Niveau '{level}' inconnu, utilisation du niveau 'medium'", level="ERROR")
            self.level = 'medium'
        
        self.config = self.level_config[self.level]

    def play(self, currentBoard: Board, validActions: list):
        super().play(currentBoard=currentBoard, validActions=validActions)
        """
        Choisit une action selon le niveau de difficulté.
        """

        #Vérifie si il faut modifier le niveau (si adaptativeTrainer)
        if self.adaptativeTrainer:
            if self.adaptativeTrainer.shouldUpgradeOpponent():
                print("ON CHANGE LE NIVEAU !!!!!!!")
                exit()

        if self.getPlayerId() == 1:
            playerId = 1
            oppopentId = -1
        else:
            playerId = -1
            oppopentId = 1
        
        # Décision : jouer stratégiquement ou aléatoirement
        if random.random() > self.config['strategic_probability']:
            # Coup aléatoire (avec une petite préférence pour le centre aux niveaux > easy)
            if self.config['center_bonus'] > 0 and 3 in validActions and random.random() < 0.3:
                return 3
            return random.choice(validActions)
        
        # --- STRATÉGIE ---
        
        # 1. Vérifier si on peut gagner immédiatement
        if self.config['check_win']:
            for col in validActions:
                temp_board = self.__simulate_move(currentBoard.board, col, playerId)
                if self.__check_win(temp_board, playerId):
                    return col
        
        # 2. Bloquer l'adversaire s'il peut gagner
        if self.config['block_opponent']:
            for col in validActions:
                temp_board = self.__simulate_move(currentBoard.board, col, oppopentId)
                if self.__check_win(temp_board, oppopentId):
                    return col
        
        # 3. Évaluer chaque coup possible (si heuristique activée)
        if self.config['use_heuristic']:
            best_score = -float('inf')
            best_cols = []
            
            for col in validActions:
                temp_board = self.__simulate_move(currentBoard.board, col, playerId)
                score = self.__count_windows(temp_board, playerId)
                
                # Bonus pour jouer au centre
                if col == 3:
                    score += self.config['center_bonus']
                elif col in [2, 4]:
                    score += self.config['center_bonus'] // 2
                
                if score > best_score:
                    best_score = score
                    best_cols = [col]
                elif score == best_score:
                    best_cols.append(col)
            
            # Ajouter de la randomness selon le niveau
            if self.config['randomness'] > 0 and random.random() < self.config['randomness']:
                return random.choice(validActions)
            
            return np.random.choice(best_cols)
        
        # 4. Si pas d'heuristique, jouer avec préférence pour le centre
        else:
            if 3 in validActions and random.random() < 0.5:
                return 3
            elif random.random() < 0.3:
                center_cols = [c for c in [2, 4] if c in validActions]
                if center_cols:
                    return random.choice(center_cols)
            return random.choice(validActions)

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
            score -= 4
        
        return score
    
    def set_level(self, new_level: str):
        """
        Change le niveau de difficulté du joueur.
        Utile pour l'apprentissage progressif (curriculum learning).
        """
        old_level = self.level
        self.level = new_level.lower()
        
        # Alias français
        if self.level in ['faible', 'facile']:
            self.level = 'easy'
        elif self.level == 'moyen':
            self.level = 'medium'
        elif self.level in ['élevé', 'difficile', 'fort']:
            self.level = 'hard'
        
        if self.level in self.level_config:
            self.config = self.level_config[self.level]
            Log.w(f"Niveau changé de '{old_level}' à '{self.level}'", level="WARNING")
        else:
            Log.w(f"Niveau '{new_level}' inconnu, niveau inchangé ('{old_level}')", level="WARNING")
            self.level = old_level
    
    def get_level(self):
        """Retourne le niveau actuel du joueur."""
        return self.level