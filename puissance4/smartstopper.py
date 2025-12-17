from puissance4.log import Log
from puissance4.history import History

class SmartStopper:
    """
    Combine plusieurs critères d'arrêt pour décision intelligente
    """
    def __init__(self, name):
        self.name = name
        print(f"SmartStopper {name}")
        
        # Early stopping : patience élevée pour RL
        self.early_stopping = EarlyStopping(
            patience=3000,      # 3000 jeux sans amélioration
            min_delta=0.01,     # 1% d'amélioration minimale
            mode='max'
        )

        # Détection d'effondrement : sensible
        self.collapse_detector = CollapseDetector(
            window=500,
            drop_threshold=0.15  # Alerte si chute de 15%
        )

        # Convergence : objectif ambitieux
        self.convergence_checker = ConvergenceChecker(
            target_score=0.85,          # 85% win rate
            stability_window=1000,      # Sur 3000 jeux
            stability_threshold=0.03    # Variance max 3%
        )

        # Limites absolues
        self.min_games = 1   # Au moins 10k jeux
        self.max_games = 300000  # Maximum 200k jeux
        
    def should_stop(self, epoch, game_count):
        """
        Retourne (should_stop, reason)
        """
        # Pas assez de jeux
        if game_count < self.min_games:
            return False, None
        
        # Maximum atteint
        if game_count >= self.max_games:
            return True, "MAX_GAMES_REACHED"
        
        # Récupérer les métriques récentes
        win_rate = self._get_recent_win_rate()
        loss_avg = self._get_recent_loss()
        
        # 1. Vérifier convergence (condition positive)
        win_history = History.getRecords(
            target=self.name, 
            attribut="win", 
            limit=2000
        )
        if self.convergence_checker(win_history, epoch):
            return True, "CONVERGENCE_ACHIEVED"
        
        # 2. Vérifier effondrement (condition d'urgence)
        if self.collapse_detector(win_rate, epoch):
            return True, "COLLAPSE_DETECTED"
        
        # 3. Vérifier early stopping (stagnation)
        if self.early_stopping(win_rate, epoch):
            return True, "EARLY_STOPPING"
        
        return False, None
    
    def _get_recent_win_rate(self, window=500):
        """Calcule le win rate sur les N derniers jeux"""
        wins = History.getRecords(target="global", attribut="win", limit=window)
        if len(wins) == 0:
            return 0.0
        return sum(wins) / len(wins)
    
    def _get_recent_loss(self, window=100):
        """Calcule la loss moyenne récente"""
        losses = History.getRecords(target=self.name, attribut="loss_avg", limit=window)
        if len(losses) == 0:
            return 0.0
        return sum(losses) / len(losses)
    
    def get_status(self):
        """Retourne un rapport de statut"""
        return {
            'early_stopping_counter': self.early_stopping.counter,
            'early_stopping_patience': self.early_stopping.patience,
            'best_score': self.early_stopping.best_score,
            'peak_score': self.collapse_detector.peak_score
        }
    
class ConvergenceChecker:
    """
    Arrête quand un objectif de performance est atteint de manière stable
    """
    def __init__(self, target_score=0.85, stability_window=2000, stability_threshold=0.03):
        """
        target_score : score cible (ex: 85% win rate)
        stability_window : nombre de jeux pour vérifier la stabilité
        stability_threshold : variance max acceptable
        """
        self.target_score = target_score
        self.stability_window = stability_window
        self.stability_threshold = stability_threshold
        
    def __call__(self, score_history, epoch):
        """
        score_history : liste des N derniers scores
        """
        if len(score_history) < self.stability_window:
            return False
        
        recent_scores = score_history[-self.stability_window:]
        mean_score = sum(recent_scores) / len(recent_scores)
        variance = sum((s - mean_score)**2 for s in recent_scores) / len(recent_scores)
        std_dev = variance ** 0.5
        
        # Objectif atteint ET stable
        if mean_score >= self.target_score and std_dev <= self.stability_threshold:
            Log.w(f"CONVERGENCE ACHIEVED!", level="WARNING")
            Log.w(f"Stable performance: {mean_score:.4f} ± {std_dev:.4f}", level="WARNING")
            return True
        
        return False
    
class CollapseDetector:
    """
    Détecte un effondrement brutal de performance
    """
    def __init__(self, window=500, drop_threshold=0.20):
        """
        window : fenêtre d'observation
        drop_threshold : chute relative déclenchant l'arrêt (ex: 20%)
        """
        self.window = window
        self.drop_threshold = drop_threshold
        self.peak_score = 0
        
    def __call__(self, current_score, epoch):
        """
        Retourne True si effondrement détecté
        """
        # Mettre à jour le pic
        if current_score > self.peak_score:
            self.peak_score = current_score
        
        # Vérifier la chute
        if self.peak_score > 0:
            relative_drop = (self.peak_score - current_score) / self.peak_score
            
            if relative_drop > self.drop_threshold:
                Log.w(f"COLLAPSE DETECTED!", level="ERROR")
                Log.w(f"Performance dropped from {self.peak_score:.4f} to {current_score:.4f}", level="ERROR")
                Log.w(f"Relative drop: {relative_drop*100:.1f}%", level="ERROR")
                return True
        
        return False
    
class EarlyStopping:
    """
    Arrête l'entraînement si la performance ne s'améliore plus
    ou commence à se dégrader
    """
    def __init__(self, patience=1000, min_delta=0.01, mode='max'):
        """
        patience : nombre de jeux sans amélioration avant arrêt
        min_delta : amélioration minimale considérée comme significative
        mode : 'max' (win_rate) ou 'min' (loss)
        """
        self.patience = patience
        self.min_delta = min_delta
        self.mode = mode
        self.counter = 0
        self.best_score = None
        self.should_stop = False
        self.best_epoch = 0
        
    def __call__(self, current_score, epoch):
        """
        Retourne True si l'entraînement doit s'arrêter
        """
        if self.best_score is None:
            self.best_score = current_score
            self.best_epoch = epoch
            return False
        
        # Vérifier si amélioration
        if self.mode == 'max':
            improved = current_score > (self.best_score + self.min_delta)
        else:
            improved = current_score < (self.best_score - self.min_delta)
        
        if improved:
            self.best_score = current_score
            self.best_epoch = epoch
            self.counter = 0
        else:
            self.counter += 1
        
        # Arrêt si patience dépassée
        if self.counter >= self.patience:
            self.should_stop = True
            Log.w(f"Early stopping triggered! No improvement for {self.patience} games.", level="WARNING")
            Log.w(f"Best score: {self.best_score:.4f} at epoch {self.best_epoch}", level="WARNING")
            return True
        
        return False