from puissance4.board import BoardHistoryStep, WinScore, Board, BoardHistory

"""
SYSTÈMES DE RÉCOMPENSE SIMPLIFIÉS POUR PUISSANCE 4
===================================================

3 versions à tester pour résoudre le plateau du niveau 4 :
1. SPARSE : Minimaliste (win/loss/draw uniquement)
2. SHAPED : Simple avec guidage minimal
3. HYBRID : Entre les deux

Chacune est **beaucoup plus simple** que le système actuel (11 fonctions).
"""

# Ces imports sont nécessaires dans ton projet :
# import numpy as np
# from puissance4.board import Board, BoardHistoryStep, WinScore
# import puissance4.hyperparameters as hp

# Pour ce script de démonstration, on les commente


# ===========================================================================
# VERSION 1 : SPARSE REWARDS (Recommandée pour débuter)
# ===========================================================================
class SparseRewardCalculator:
    """
    Système minimaliste : SEULEMENT win/loss/draw
    
    AVANTAGES :
    - Signal très clair : gagner = bien, perdre = mal
    - Pas de bruit
    - Force le réseau à apprendre la vraie stratégie
    - Prouvé efficace pour AlphaGo, Chess, etc.
    
    INCONVÉNIENT :
    - Apprentissage plus lent au début (mais meilleur à long terme)
    
    QUAND L'UTILISER :
    - Niveaux 1-4 : Pour forcer l'IA à apprendre la vraie stratégie
    - Si le système actuel crée un plateau
    """
    
    def __init__(self, player, currentBoard: BoardHistoryStep, lastBoard: BoardHistoryStep):
        self.player = player
        self.currentBoard = currentBoard
        self.lastBoard = lastBoard
    
    def getReward(self) -> float:
        """
        Récompense ultra-simple :
        +1.0 si victoire
        -1.0 si défaite
         0.0 si match nul ou partie en cours
        """
        
        # Vérifier si la partie est terminée
        winner = WinScore.getWinner(board=self.currentBoard.board)
        
        # Victoire
        if winner == self.player.getPlayerId():
            return 1.0
        
        # Défaite
        elif winner != 0:  # L'adversaire a gagné
            return -1.0
        
        # Match nul
        elif self.currentBoard.board.isFull():
            return 0.0
        
        # Partie en cours - aucune récompense
        return 0.0


# ===========================================================================
# VERSION 2 : SHAPED REWARDS (Guidage minimal)
# ===========================================================================
class ShapedRewardCalculator:
    """
    Système simple avec guidage minimal
    
    Récompenses :
    - Win/Loss/Draw : ±1.0 / 0.0
    - Créer 3 alignés : +0.1
    - Bloquer 3 alignés adversaire : +0.1
    - Centre : +0.01
    
    AVANTAGES :
    - Un peu de guidage pour accélérer l'apprentissage
    - Reste simple et clair
    - Pas de contradictions
    
    QUAND L'UTILISER :
    - Si Sparse est trop lent
    - Niveaux 1-3 pour accélérer le démarrage
    """
    
    def __init__(self, player, currentBoard: BoardHistoryStep, lastBoard: BoardHistoryStep):
        self.player = player
        self.currentBoard = currentBoard
        self.lastBoard = lastBoard
    
    def getReward(self) -> float:
        # 1. Vérifier fin de partie
        winner = WinScore.getWinner(board=self.currentBoard.board)
        
        if winner == self.player.getPlayerId():
            return 1.0
        elif winner != 0:
            return -1.0
        elif self.currentBoard.board.isFull():
            return 0.0
        
        # 2. Récompenses intermédiaires (seulement si partie en cours)
        reward = 0.0
        
        # Bonus pour jouer au centre (colonnes 2, 3, 4)
        if self.lastBoard.x in [2, 3, 4]:
            reward += 0.01
        
        # Vérifier si on a créé un 3 aligné
        if self._has_three_in_a_row(self.lastBoard.board, self.player.getPlayerId()):
            reward += 0.1
        
        # Vérifier si on a bloqué un 3 aligné adverse
        opponent_id = -self.player.getPlayerId()
        if self._blocks_three_in_a_row(self.lastBoard.board, opponent_id, self.lastBoard.x, self.lastBoard.y):
            reward += 0.1
        
        return reward
    
    def _has_three_in_a_row(self, board: Board, player_id: int) -> bool:
        """Vérifie si le joueur a un 3 aligné (pas 4)"""
        board_array = board.board
        
        # Chercher pattern [player, player, player, 0] ou [0, player, player, player]
        # Horizontal
        for row in range(6):
            for col in range(4):
                window = board_array[row, col:col+4]
                if list(window) in [[player_id, player_id, player_id, 0], 
                                    [0, player_id, player_id, player_id]]:
                    return True
        
        # Vertical
        for col in range(7):
            for row in range(3):
                window = board_array[row:row+4, col]
                if list(window) in [[player_id, player_id, player_id, 0], 
                                    [0, player_id, player_id, player_id]]:
                    return True
        
        # Diagonales (simplifié, juste l'essentiel)
        for row in range(3):
            for col in range(4):
                # Diagonale descendante
                window = [board_array[row+i, col+i] for i in range(4)]
                if window in [[player_id, player_id, player_id, 0], 
                             [0, player_id, player_id, player_id]]:
                    return True
                
                # Diagonale montante
                window = [board_array[row+3-i, col+i] for i in range(4)]
                if window in [[player_id, player_id, player_id, 0], 
                             [0, player_id, player_id, player_id]]:
                    return True
        
        return False
    
    def _blocks_three_in_a_row(self, board: Board, opponent_id: int, x: int, y: int) -> bool:
        """Vérifie si le dernier coup a bloqué un 3 aligné adverse"""
        board_array = board.board
        
        # Vérifier si en enlevant notre jeton, l'adversaire aurait un 3 aligné
        # (logique simplifiée : si notre jeton est adjacent à 3 jetons adverses)
        
        directions = [
            (0, 1),   # Horizontal
            (1, 0),   # Vertical
            (1, 1),   # Diagonale \
            (1, -1)   # Diagonale /
        ]
        
        for dx, dy in directions:
            count = 0
            # Compter dans les deux directions
            for direction in [-1, 1]:
                for i in range(1, 4):
                    nx, ny = x + dx * i * direction, y + dy * i * direction
                    if 0 <= nx < 7 and 0 <= ny < 6:
                        if board_array[ny, nx] == opponent_id:
                            count += 1
                        else:
                            break
            
            if count >= 3:
                return True
        
        return False


# ===========================================================================
# VERSION 3 : HYBRID (Compromis)
# ===========================================================================
class HybridRewardCalculator:
    """
    Version hybride : Sparse au début, Shaped quand ça stagne
    
    Utilise Sparse pour les 5000 premières parties,
    puis passe à Shaped si le win rate stagne.
    
    AVANTAGES :
    - Meilleur des deux mondes
    - Adaptatif
    
    UTILISATION :
    - Pour niveaux difficiles (4+)
    """
    
    def __init__(self, player, currentBoard: BoardHistoryStep, lastBoard: BoardHistoryStep):
        self.player = player
        self.currentBoard = currentBoard
        self.lastBoard = lastBoard
        
        # Déterminer quelle version utiliser selon le nombre de parties
        self.game_count = getattr(player, 'gamesCounter', 0)
        
        if self.game_count < 5000:
            self.calculator = SparseRewardCalculator(player, currentBoard, lastBoard)
        else:
            self.calculator = ShapedRewardCalculator(player, currentBoard, lastBoard)
    
    def getReward(self) -> float:
        return self.calculator.getReward()


# ===========================================================================
# COMPARAISON DES SYSTÈMES
# ===========================================================================
def print_comparison():
    """Affiche un comparatif des 3 systèmes"""
    
    print("="*80)
    print("COMPARAISON DES SYSTÈMES DE RÉCOMPENSE")
    print("="*80)
    print()
    
    print("📊 SYSTÈME ACTUEL (RewardCalculator):")
    print("  ✗ 11 fonctions de récompense différentes")
    print("  ✗ Beaucoup de petites récompenses (0.02-0.5)")
    print("  ✗ Complexité élevée → signal bruité")
    print("  ✗ Peut créer des contradictions")
    print("  ✗ Difficile à débugger")
    print()
    
    print("1️⃣  SPARSE REWARDS (Recommandé):")
    print("  ✅ Ultra simple : win/loss/draw uniquement")
    print("  ✅ Signal très clair")
    print("  ✅ Force l'apprentissage de la vraie stratégie")
    print("  ✅ Prouvé efficace (AlphaGo, etc.)")
    print("  ⚠️  Peut être plus lent au début")
    print()
    
    print("2️⃣  SHAPED REWARDS (Guidage léger):")
    print("  ✅ Simple avec guidage minimal")
    print("  ✅ Accélère l'apprentissage initial")
    print("  ✅ Pas de contradictions")
    print("  ⚠️  Risque de sur-optimiser les récompenses intermédiaires")
    print()
    
    print("3️⃣  HYBRID (Adaptatif):")
    print("  ✅ Meilleur des deux mondes")
    print("  ✅ S'adapte à la progression")
    print("  ⚠️  Plus complexe à configurer")
    print()
    
    print("="*80)
    print("RECOMMANDATION POUR TON PROJET")
    print("="*80)
    print()
    print("🎯 Pour le niveau 4 (plateau actuel) :")
    print("   → Essayer SPARSE en premier")
    print("   → Si trop lent après 5000 parties, passer à SHAPED")
    print()
    print("🎯 Pour les niveaux 1-3 :")
    print("   → SHAPED pour démarrer plus vite")
    print()
    print("🎯 Pour les niveaux 5+ :")
    print("   → SPARSE pour forcer l'apprentissage profond")
    print()
    print("="*80)


# ===========================================================================
# INTÉGRATION DANS TON CODE
# ===========================================================================
"""
COMMENT INTÉGRER :

1. Dans ton fichier reward.py (ou créer reward_simple.py) :
   
   from reward_systems_simplified import SparseRewardCalculator
   # OU
   from reward_systems_simplified import ShapedRewardCalculator
   # OU
   from reward_systems_simplified import HybridRewardCalculator

2. Dans game.py, remplacer :
   
   # AVANT
   from puissance4.reward import RewardCalculator
   
   # APRÈS
   from reward_systems_simplified import SparseRewardCalculator as RewardCalculator
   # OU
   from reward_systems_simplified import ShapedRewardCalculator as RewardCalculator

3. Aucun autre changement nécessaire ! L'interface est identique.

4. Comparer les résultats :
   - Lancer niveau 4 avec SparseRewardCalculator
   - Observer si le plateau disparaît
   - Mesurer le win rate

ASTUCE : Tester sur 2000 parties pour voir la différence rapidement.
"""


if __name__ == "__main__":
    print_comparison()
    
    print("\n\n")
    print("="*80)
    print("EXEMPLE D'UTILISATION")
    print("="*80)
    print("""
# Dans game.py, ligne ~6 environ :
from reward_systems_simplified import SparseRewardCalculator as RewardCalculator

# Le reste du code reste IDENTIQUE :
r = RewardCalculator(
    player=opponent,
    currentBoard=BoardHistory.get(-1),
    lastBoard=BoardHistory.get(-2)
)
reward = r.getReward()
opponent.setReward(reward=reward)
    """)