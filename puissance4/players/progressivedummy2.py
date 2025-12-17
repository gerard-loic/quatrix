from puissance4.players.player import Player
from puissance4.board import Board
import random
import numpy as np
from puissance4.log import Log

class ProgressiveDummy(Player):
    """
    Joueur de Puissance 4 avec 10 niveaux de difficulté progressifs.
    
    Niveaux disponibles: 1 à 10
    - Niveaux 1-2: Très facile - Jeu quasi aléatoire
    - Niveaux 3-4: Facile - Commence à jouer stratégiquement
    - Niveaux 5-6: Moyen - Gagne et bloque l'adversaire
    - Niveaux 7-8: Difficile - Utilise l'heuristique
    - Niveaux 9-10: Expert - Jeu optimal
    """
    
    def __init__(self, name: str, level: int = 5, adaptativeTrainer=None):
        super().__init__(type="Dummy1", name=name)
        self.adaptativeTrainer = adaptativeTrainer
        
        # Conversion des anciens noms de niveaux vers les nouveaux
        if isinstance(level, str):
            level = self._convert_legacy_level(level)
        
        # Validation du niveau
        if not isinstance(level, int) or level < 1 or level > 10:
            Log.w(f"Niveau '{level}' invalide, utilisation du niveau 5", level="ERROR")
            level = 5
        
        self.level = level
        self.config = self._generate_config(level)
    
    def _convert_legacy_level(self, level_str: str) -> int:
        """Convertit les anciens noms de niveaux en niveaux numériques"""
        level_str = level_str.lower()
        mapping = {
            'easy': 2, 'faible': 2, 'facile': 2,
            'medium': 5, 'moyen': 5,
            'hard': 9, 'élevé': 9, 'difficile': 9, 'fort': 9
        }
        return mapping.get(level_str, 5)
    
    def _generate_config(self, level: int) -> dict:
        """
        Génère la configuration pour un niveau donné (1-10).
        Les paramètres évoluent progressivement entre les niveaux.
        """
        # Normaliser le niveau entre 0 et 1
        normalized = (level - 1) / 9  # 0 pour niveau 1, 1 pour niveau 10
        
        # Calcul de strategic_probability (0.1 -> 1.0)
        strategic_probability = 0.1 + (normalized * 0.9)
        
        # Calcul de randomness (inverse de strategic_probability, 0.9 -> 0.0)
        randomness = 0.9 - (normalized * 0.9)
        
        # Calcul du center_bonus (0 -> 4)
        center_bonus = int(normalized * 4)
        
        # Détermination des booléens selon les paliers
        check_win = level >= 2  # Dès le niveau 2
        block_opponent = level >= 4  # À partir du niveau 4
        use_heuristic = level >= 7  # À partir du niveau 7
        
        # Ajustement fin pour les niveaux très élevés
        if level >= 9:
            strategic_probability = 1.0
            randomness = 0.0
            center_bonus = 4
        
        config = {
            'strategic_probability': strategic_probability,
            'check_win': check_win,
            'block_opponent': block_opponent,
            'use_heuristic': use_heuristic,
            'center_bonus': center_bonus,
            'randomness': randomness
        }
        
        return config

    def play(self, currentBoard: Board, validActions: list):
        super().play(currentBoard=currentBoard, validActions=validActions)
        """
        Choisit une action selon le niveau de difficulté.
        """

        # Vérifie si il faut modifier le niveau (si adaptativeTrainer)
        if self.adaptativeTrainer:
            if self.adaptativeTrainer.shouldUpgradeOpponent():
                current_level = self.get_level()
                if current_level < 10:
                    self.set_level(current_level + 1)
                    Log.w(f"Niveau upgradé automatiquement à {current_level + 1}", level="INFO")

        if self.getPlayerId() == 1:
            playerId = 1
            oppopentId = -1
        else:
            playerId = -1
            oppopentId = 1
        
        # Décision : jouer stratégiquement ou aléatoirement
        if random.random() > self.config['strategic_probability']:
            # Coup aléatoire (avec une petite préférence pour le centre aux niveaux > 1)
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
    
    def set_level(self, new_level: int):
        """
        Change le niveau de difficulté du joueur.
        Utile pour l'apprentissage progressif (curriculum learning).
        
        Args:
            new_level: Nouveau niveau (1-10) ou ancien format texte
        """
        # Conversion des anciens noms de niveaux
        if isinstance(new_level, str):
            new_level = self._convert_legacy_level(new_level)
        
        old_level = self.level
        
        # Validation du niveau
        if not isinstance(new_level, int) or new_level < 1 or new_level > 10:
            Log.w(f"Niveau '{new_level}' invalide, niveau inchangé ({old_level})", level="WARNING")
            return
        
        self.level = new_level
        self.config = self._generate_config(new_level)
        Log.w(f"Niveau changé de {old_level} à {self.level}", level="INFO")
    
    def get_level(self) -> int:
        """Retourne le niveau actuel du joueur (1-10)."""
        return self.level
    
    def get_config_info(self) -> str:
        """
        Retourne une description textuelle de la configuration actuelle.
        Utile pour le debugging et le monitoring.
        """
        info = f"Niveau {self.level}/10:\n"
        info += f"  - Stratégie: {self.config['strategic_probability']:.1%}\n"
        info += f"  - Randomness: {self.config['randomness']:.1%}\n"
        info += f"  - Gagne si possible: {self.config['check_win']}\n"
        info += f"  - Bloque adversaire: {self.config['block_opponent']}\n"
        info += f"  - Heuristique complète: {self.config['use_heuristic']}\n"
        info += f"  - Bonus centre: {self.config['center_bonus']}\n"
        return info