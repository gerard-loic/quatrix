"""
Best Model Saver - Système de sauvegarde du meilleur modèle pendant l'entraînement
===================================================================================

Sauvegarde automatiquement le modèle quand les performances s'améliorent.
Supporte plusieurs métriques : win_rate, loss, indicator, score
"""

import torch
import os
import shutil
from pathlib import Path
from puissance4.history import History
from puissance4.log import Log
import puissance4.hyperparameters as hp


class BestModelSaver:
    """
    Gestionnaire de sauvegarde du meilleur modèle pendant l'entraînement.
    
    Usage:
        saver = BestModelSaver(
            model_name="v1-lvl1",
            metric="win_rate",
            mode="max",
            patience=1000
        )
        
        # Dans la boucle d'entraînement, tous les N jeux:
        if game_number % 100 == 0:
            saver.check_and_save(player, game_number)
        
        # À la fin:
        saver.restore_best_model(player)
    """
    
    def __init__(self, model_name: str, metric: str = "win_rate", 
                 mode: str = "max", patience: int = 1000, 
                 min_games: int = 1000, eval_window: int = 500):
        """
        Args:
            model_name: Nom du modèle (ex: "v1-lvl1")
            metric: Métrique à suivre ("win_rate", "loss", "indicator", "score")
            mode: "max" (maximiser) ou "min" (minimiser)
            patience: Nombre de jeux sans amélioration avant d'arrêter
            min_games: Nombre minimum de jeux avant de commencer à sauvegarder
            eval_window: Nombre de jeux pour calculer la métrique (moyenne)
        """
        self.model_name = model_name
        self.metric = metric
        self.mode = mode
        self.patience = patience
        self.min_games = min_games
        self.eval_window = eval_window
        
        # Meilleure valeur observée
        if mode == "max":
            self.best_value = float('-inf')
        else:
            self.best_value = float('inf')
        
        # Jeu où le meilleur modèle a été sauvegardé
        self.best_game_number = 0
        
        # Nombre de jeux depuis la dernière amélioration
        self.games_without_improvement = 0
        
        # Chemins de sauvegarde
        self.best_model_path = f"{hp.FOLDER_MODELS}{model_name}_best.pth"
        self.checkpoint_path = f"{hp.FOLDER_MODELS}{model_name}_checkpoint.pth"
        
        # Historique des métriques
        self.history = []
        
        Log.w(f"BestModelSaver initialisé:", level="WARNING")
        Log.w(f"  Modèle: {model_name}", level="WARNING")
        Log.w(f"  Métrique: {metric} ({mode})", level="WARNING")
        Log.w(f"  Patience: {patience} jeux", level="WARNING")
        Log.w(f"  Fenêtre évaluation: {eval_window} jeux", level="WARNING")
    
    def _calculate_metric(self, player_name: str) -> float:
        """
        Calcule la métrique actuelle.
        
        Args:
            player_name: Nom du joueur
        
        Returns:
            float: Valeur de la métrique
        """
        if self.metric == "win_rate":
            # Taux de victoires
            wins = History.getRecords(target="global", attribut="win", limit=self.eval_window)
            if len(wins) < self.eval_window:
                return float('-inf') if self.mode == "max" else float('inf')
            win_rate = sum([1 for w in wins if w == 1]) / len(wins)
            return win_rate
        
        elif self.metric == "loss":
            # Loss moyenne
            losses = History.getRecords(target=player_name, attribut="loss_avg", limit=self.eval_window)
            if len(losses) < self.eval_window:
                return float('-inf') if self.mode == "max" else float('inf')
            avg_loss = sum(losses) / len(losses)
            return avg_loss
        
        elif self.metric == "indicator":
            # Indicateur (victoires - défaites) / total
            wins = History.getRecords(target="global", attribut="win", limit=self.eval_window)
            if len(wins) < self.eval_window:
                return float('-inf') if self.mode == "max" else float('inf')
            
            victories = sum([1 for w in wins if w == 1])
            defeats = sum([1 for w in wins if w == 0])
            indicator = (victories - defeats) / len(wins)
            return indicator
        
        elif self.metric == "score":
            # Score moyen
            scores = History.getRecords(target=player_name, attribut="score_avg", limit=self.eval_window)
            if len(scores) < self.eval_window:
                return float('-inf') if self.mode == "max" else float('inf')
            avg_score = sum(scores) / len(scores)
            return avg_score
        
        else:
            raise ValueError(f"Métrique inconnue: {self.metric}")
    
    def _is_better(self, current: float, best: float) -> bool:
        """
        Détermine si la valeur actuelle est meilleure que la meilleure.
        
        Args:
            current: Valeur actuelle
            best: Meilleure valeur
        
        Returns:
            bool: True si current est meilleur
        """
        if self.mode == "max":
            return current > best
        else:
            return current < best
    
    def check_and_save(self, player, game_number: int) -> bool:
        """
        Vérifie si le modèle s'est amélioré et le sauvegarde si c'est le cas.
        
        Args:
            player: Instance de AiPlayer
            game_number: Numéro de la partie actuelle
        
        Returns:
            bool: True si le modèle a été sauvegardé
        """
        # Ne pas évaluer avant min_games
        if game_number < self.min_games:
            return False
        
        # Calculer la métrique actuelle
        current_value = self._calculate_metric(player.getName())
        
        # Enregistrer dans l'historique
        self.history.append({
            'game': game_number,
            'value': current_value,
            'is_best': False
        })
        
        # Vérifier si c'est une amélioration
        if self._is_better(current_value, self.best_value):
            # Nouvelle meilleure valeur !
            improvement = abs(current_value - self.best_value)
            self.best_value = current_value
            self.best_game_number = game_number
            self.games_without_improvement = 0
            
            # Marquer dans l'historique
            self.history[-1]['is_best'] = True
            
            # Sauvegarder le modèle
            self._save_model(player, game_number)
            
            Log.w(f"", level="WARNING")
            Log.w(f"{'='*80}", level="WARNING")
            Log.w(f"🏆 NOUVEAU MEILLEUR MODÈLE !", level="WARNING")
            Log.w(f"{'='*80}", level="WARNING")
            Log.w(f"Partie: {game_number}", level="WARNING")
            Log.w(f"Métrique ({self.metric}): {current_value:.4f} (amélioration: {improvement:+.4f})", level="WARNING")
            Log.w(f"Sauvegardé: {self.best_model_path}", level="WARNING")
            Log.w(f"{'='*80}", level="WARNING")
            Log.w(f"", level="WARNING")
            
            return True
        
        else:
            # Pas d'amélioration
            self.games_without_improvement = game_number - self.best_game_number
            
            # Log tous les 1000 jeux
            if self.games_without_improvement % 1000 == 0 and self.games_without_improvement > 0:
                Log.w(f"⏳ {self.games_without_improvement} jeux sans amélioration "
                      f"(meilleur: {self.best_value:.4f} à partie {self.best_game_number})", 
                      level="WARNING")
            
            return False
    
    def _save_model(self, player, game_number: int):
        """
        Sauvegarde le modèle actuel comme meilleur modèle.
        
        Args:
            player: Instance de AiPlayer
            game_number: Numéro de la partie
        """
        # Sauvegarder le modèle complet
        torch.save({
            'state_dict': player.brain.model.state_dict(),
            'optimizer': player.brain.optimizer.state_dict(),
            'game_number': game_number,
            'metric': self.metric,
            'metric_value': self.best_value,
            'epsilon': player.brain.epsilon
        }, self.best_model_path)
        
        # Créer aussi un checkpoint de sécurité
        shutil.copy(self.best_model_path, self.checkpoint_path)
    
    def restore_best_model(self, player) -> bool:
        """
        Restaure le meilleur modèle sauvegardé.
        
        Args:
            player: Instance de AiPlayer
        
        Returns:
            bool: True si restauration réussie
        """
        if not os.path.isfile(self.best_model_path):
            Log.w(f"⚠️ Aucun meilleur modèle trouvé à {self.best_model_path}", level="WARNING")
            return False
        
        try:
            Log.w(f"", level="WARNING")
            Log.w(f"{'='*80}", level="WARNING")
            Log.w(f"📥 RESTAURATION DU MEILLEUR MODÈLE", level="WARNING")
            Log.w(f"{'='*80}", level="WARNING")
            
            checkpoint = torch.load(self.best_model_path)
            
            player.brain.model.load_state_dict(checkpoint['state_dict'])
            player.brain.optimizer.load_state_dict(checkpoint['optimizer'])
            
            if 'epsilon' in checkpoint:
                player.brain.epsilon = checkpoint['epsilon']
            
            Log.w(f"Modèle: {self.best_model_path}", level="WARNING")
            Log.w(f"Partie: {checkpoint.get('game_number', 'inconnue')}", level="WARNING")
            Log.w(f"Métrique ({self.metric}): {checkpoint.get('metric_value', 'inconnue')}", level="WARNING")
            Log.w(f"{'='*80}", level="WARNING")
            Log.w(f"", level="WARNING")
            
            return True
            
        except Exception as e:
            Log.w(f"❌ Erreur lors de la restauration: {e}", level="ERROR")
            return False
    
    def should_stop_early(self) -> bool:
        """
        Détermine si l'entraînement devrait s'arrêter (early stopping).
        
        Returns:
            bool: True si patience dépassée
        """
        if self.games_without_improvement >= self.patience:
            Log.w(f"", level="WARNING")
            Log.w(f"{'='*80}", level="WARNING")
            Log.w(f"⏹️ EARLY STOPPING DÉCLENCHÉ", level="WARNING")
            Log.w(f"{'='*80}", level="WARNING")
            Log.w(f"{self.games_without_improvement} jeux sans amélioration (patience: {self.patience})", level="WARNING")
            Log.w(f"Meilleur modèle: partie {self.best_game_number}, {self.metric}={self.best_value:.4f}", level="WARNING")
            Log.w(f"{'='*80}", level="WARNING")
            Log.w(f"", level="WARNING")
            return True
        return False
    
    def get_summary(self) -> dict:
        """
        Retourne un résumé de la sauvegarde.
        
        Returns:
            dict: Informations sur le meilleur modèle
        """
        return {
            'model_name': self.model_name,
            'metric': self.metric,
            'best_value': self.best_value,
            'best_game': self.best_game_number,
            'games_without_improvement': self.games_without_improvement,
            'total_checks': len(self.history),
            'improvements': sum([1 for h in self.history if h['is_best']])
        }
    
    def print_summary(self):
        """Affiche un résumé de l'entraînement"""
        summary = self.get_summary()
        
        print(f"\n{'='*80}")
        print(f"📊 RÉSUMÉ DE L'ENTRAÎNEMENT")
        print(f"{'='*80}")
        print(f"Modèle: {summary['model_name']}")
        print(f"Métrique: {summary['metric']}")
        print(f"Meilleure valeur: {summary['best_value']:.4f} (partie {summary['best_game']})")
        print(f"Améliorations: {summary['improvements']}")
        print(f"Vérifications: {summary['total_checks']}")
        print(f"Jeux sans amélioration: {summary['games_without_improvement']}")
        print(f"{'='*80}\n")

