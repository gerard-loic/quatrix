from puissance4.game import Game
from puissance4.history import History
from puissance4.log import Log
from puissance4.players.player import Player
from puissance4.board import Board
import pandas as pd
import time
from datetime import datetime
import puissance4.hyperparameters as hp
from pathlib import Path
from puissance4.bestmodelsaver import BestModelSaver

class GameSessionEnhanced:
    """
    Version améliorée de GameSession avec gestion du curriculum learning
    et critères de passage automatiques entre niveaux.
    """
    
    def __init__(self, player1Controller:Player, player2Controller:Player, 
                 level:int=1, gameCount:int=None, use_adaptive_episodes:bool=True, 
                save_best_model:bool=True,          # ← NOUVEAU
                best_model_metric:str="indicator",  # ← NOUVEAU
                best_model_patience:int=3000):      # ← NOUVEAU):
        

        self.player1 = player1Controller
        self.player2 = player2Controller
        self.level = level
        
        # Configuration du nombre de parties par niveau
        self.target_games_per_level = {
            1: 8000, 2: 8000, 3: 8000,
            4: 12000, 5: 12000, 6: 12000,
            7: 15000, 8: 15000,
            9: 20000, 10: 20000
        }
        
        self.min_games_per_level = {
            1: 5000, 2: 5000, 3: 5000,
            4: 8000, 5: 8000, 6: 8000,
            7: 10000, 8: 10000,
            9: 15000, 10: 15000
        }
        
        self.max_games_per_level = {
            1: 12000, 2: 12000, 3: 12000,
            4: 18000, 5: 18000, 6: 18000,
            7: 22000, 8: 22000,
            9: 30000, 10: 30000
        }
        
        # Utiliser le nombre adaptatif ou un nombre fixe
        self.use_adaptive_episodes = use_adaptive_episodes
        if gameCount is not None:
            self.gameCount = gameCount
            self.use_adaptive_episodes = False
        else:
            self.gameCount = self.target_games_per_level.get(level, 10000)
        
        # Numéro de la partie courante
        self.gameNumber = 0
        
        # Sauvegarde automatique des statistiques
        self.autoSaveStats = []
        
        # Dernier état board de la dernière partie terminée
        self.lastBoard = None
        
        # Timestamp démarrage
        self.timestampStart = 0
        
        # Vérification des critères tous les N jeux
        self.check_criteria_every = 100

        # ✅ AJOUT: Best Model Saver
        self.save_best_model = save_best_model
        self.best_model_saver = None
       
        if save_best_model and hasattr(player1Controller, 'brain'):
           self.best_model_saver = BestModelSaver(
               model_name=player1Controller.config.NAME,
               metric=best_model_metric,
               mode="max" if best_model_metric != "loss" else "min",
               patience=best_model_patience,
               min_games=min(1000, self.min_games_per_level.get(level, 1000)),
               eval_window=500
           )
           
           Log.w(f"💾 Best Model Saver activé:", level="WARNING")
           Log.w(f"   Métrique: {best_model_metric}", level="WARNING")
           Log.w(f"   Patience: {best_model_patience} jeux", level="WARNING")

    def setAutoSaveStats(self, target:str, folderName:str, everyEpoch:int=100):
        repertoire = Path(f"{hp.FOLDER_STATS}{folderName}")
        repertoire.mkdir(exist_ok=True)

        self.autoSaveStats = [
            {
                "filename" : f"{hp.FOLDER_STATS}{folderName}/score.csv",
                "target" : target,
                "attribute" : "score",
                "everyEpoch" : everyEpoch
            },
            {
                "filename" : f"{hp.FOLDER_STATS}{folderName}/score-avg.csv",
                "target" : target,
                "attribute" : "score_avg",
                "everyEpoch" : everyEpoch
            },
            {
                "filename" : f"{hp.FOLDER_STATS}{folderName}/result.csv",
                "target" : "global",
                "attribute" : "win",
                "everyEpoch" : everyEpoch
            },
            {
                "filename" : f"{hp.FOLDER_STATS}{folderName}/result-avg.csv",
                "target" : "global",
                "attribute" : "win_avg",
                "everyEpoch" : everyEpoch
            },
            {
                "filename" : f"{hp.FOLDER_STATS}{folderName}/epsilon.csv",
                "target" : target,
                "attribute" : "epsilon",
                "everyEpoch" : everyEpoch
            },
            {
                "filename" : f"{hp.FOLDER_STATS}{folderName}/loss.csv",
                "target" : target,
                "attribute" : "loss",
                "everyEpoch" : everyEpoch
            },
            {
                "filename" : f"{hp.FOLDER_STATS}{folderName}/loss-avg.csv",
                "target" : target,
                "attribute" : "loss_avg",
                "everyEpoch" : everyEpoch
            }
        ]

    def check_advancement_criteria(self, player_name:str):
        """
        Vérifie si les critères sont remplis pour passer au niveau suivant.
        
        Cette fonction centralise la logique de passage de niveau qui était
        auparavant dans shouldUpgradeOpponent() de AiPlayer.
        
        Returns:
            tuple: (should_advance: bool, reason: str, details: dict)
        """
        
        # 1. Vérifier le nombre minimum de parties
        min_games = self.min_games_per_level.get(self.level, 5000)
        if self.gameNumber < min_games:
            return False, f"Minimum de {min_games} parties non atteint", {
                'games_played': self.gameNumber,
                'min_required': min_games,
                'progress': f"{(self.gameNumber/min_games)*100:.1f}%"
            }
        
        # 2. Vérifier le win rate (> 70% sur 500 dernières parties)
        wins = History.getRecords(target=player_name, attribut="win", limit=500)
        
        if len(wins) < 500:
            return False, "Pas assez d'historique (500 parties minimum)", {
                'history_size': len(wins)
            }
        
        win_rate = sum([1 for w in wins if w == 1]) / len(wins)
        
        if win_rate < 0.70:
            return False, f"Win rate insuffisant: {win_rate:.1%} (cible: 70%)", {
                'win_rate': win_rate,
                'target': 0.70
            }
        
        # 3. Vérifier la stabilité de la loss (variation < 5% sur 2000 épisodes)
        losses = History.getRecords(target=player_name, attribut="loss_avg", limit=2000)
        
        if len(losses) < 2000:
            return False, "Pas assez d'historique de loss (2000 épisodes minimum)", {
                'history_size': len(losses)
            }
        
        loss_last_500 = losses[-500:]
        loss_prev_500 = losses[-1000:-500]
        
        avg_loss_last = sum(loss_last_500) / len(loss_last_500) if loss_last_500 else 0
        avg_loss_prev = sum(loss_prev_500) / len(loss_prev_500) if loss_prev_500 else 0
        
        if avg_loss_prev > 0:
            loss_variation = abs(avg_loss_last - avg_loss_prev) / avg_loss_prev
        else:
            loss_variation = 0
        
        if loss_variation > 0.05:
            return False, f"Loss pas stable (variation: {loss_variation:.1%} > 5%)", {
                'loss_variation': loss_variation,
                'avg_loss_recent': avg_loss_last,
                'avg_loss_previous': avg_loss_prev
            }
        
        # 4. Vérifier que epsilon a convergé (optionnel mais recommandé)
        epsilons = History.getRecords(target=player_name, attribut="epsilon", limit=10)
        
        if len(epsilons) > 0:
            current_epsilon = epsilons[-1]
            # On vérifie que epsilon est proche de sa valeur minimale
            # (tolérance de 10%)
            if hasattr(self.player1, 'brain'):
                epsilon_min = self.player1.brain.epsilon_min
                if current_epsilon > epsilon_min * 1.1:
                    return False, f"Epsilon pas convergé: {current_epsilon:.3f} (min: {epsilon_min:.3f})", {
                        'current_epsilon': current_epsilon,
                        'epsilon_min': epsilon_min
                    }
        
        # 5. Vérifier qu'on n'a pas dépassé le maximum
        max_games = self.max_games_per_level.get(self.level, 20000)
        if self.gameNumber >= max_games:
            return True, f"Maximum de {max_games} parties atteint (passage forcé)", {
                'games_played': self.gameNumber,
                'max_allowed': max_games,
                'forced': True
            }
        
        # ✅ Tous les critères sont remplis !
        return True, "Tous les critères de passage sont remplis ✅", {
            'games_played': self.gameNumber,
            'win_rate': win_rate,
            'loss_stable': True,
            'epsilon_converged': True
        }

    def should_continue_training(self):
        """
        Détermine si l'entraînement doit continuer au niveau actuel.
        
        Returns:
            tuple: (should_continue: bool, reason: str)
        """
        
        # Si on n'utilise pas l'adaptation, suivre le nombre fixe
        if not self.use_adaptive_episodes:
            if self.gameNumber >= self.gameCount:
                return False, f"Nombre cible de {self.gameCount} parties atteint"
            return True, f"Entraînement en cours ({self.gameNumber}/{self.gameCount})"
        
        # Vérifier les critères uniquement tous les N jeux
        if self.gameNumber % self.check_criteria_every != 0:
            return True, "Entraînement en cours (vérification dans quelques parties)"
        
        # Vérifier le minimum absolu
        min_games = self.min_games_per_level.get(self.level, 5000)
        if self.gameNumber < min_games:
            return True, f"Minimum non atteint ({self.gameNumber}/{min_games})"
        
        # Vérifier les critères de passage
        player_name = self.player1.getName()
        should_advance, reason, details = self.check_advancement_criteria(player_name)
        
        if should_advance:
            Log.w(f"\n{'='*80}", level="WARNING")
            Log.w(f"🎯 NIVEAU {self.level} COMPLÉTÉ !", level="WARNING")
            Log.w(f"Raison: {reason}", level="WARNING")
            Log.w(f"Détails: {details}", level="WARNING")
            Log.w(f"{'='*80}\n", level="WARNING")
            return False, reason
        
        # Vérifier le maximum (sécurité)
        max_games = self.max_games_per_level.get(self.level, 20000)
        if self.gameNumber >= max_games:
            Log.w(f"\n⚠️ Maximum de {max_games} parties atteint, passage forcé", level="WARNING")
            return False, f"Maximum atteint (passage forcé)"
        
        return True, f"Entraînement en cours - {reason}"

    def play(self):
        """Lance l'entraînement avec gestion adaptative du nombre de parties"""
        self.timestampStart = time.time()
        
        Log.w(f"\n{'='*80}", level="WARNING")
        Log.w(f"🚀 DÉBUT ENTRAÎNEMENT NIVEAU {self.level}", level="WARNING")
        Log.w(f"Mode: {'Adaptatif' if self.use_adaptive_episodes else 'Fixe'}", level="WARNING")
        Log.w(f"Cible: {self.gameCount} parties", level="WARNING")
        Log.w(f"{'='*80}\n", level="WARNING")

        # ✅ AJOUT: Log du Best Model Saver
        if self.best_model_saver:
           Log.w(f"💾 Sauvegarde meilleur modèle: ACTIVÉE", level="WARNING")
       
        Log.w(f"{'='*80}\\n", level="WARNING")
        
        while True:
            # Jouer une partie
            self.__newGame()
            self.__saveStats(self.gameNumber)

            # ✅ AJOUT: Vérifier et sauvegarder meilleur modèle
            if self.best_model_saver and self.gameNumber % 100 == 0:
               self.best_model_saver.check_and_save(self.player1, self.gameNumber)
            
            # Vérifier si on doit continuer
            should_continue, reason = self.should_continue_training()
            
            # Afficher le statut tous les check_criteria_every jeux
            if self.gameNumber % self.check_criteria_every == 0:
                self.__print_training_status(reason)
            
            if not should_continue:
                Log.w(f"\n🏁 Entraînement terminé: {reason}", level="WARNING")
                break

        
        # ✅ AJOUT: Restaurer meilleur modèle
        if self.best_model_saver:
           self.best_model_saver.print_summary()
           self.best_model_saver.restore_best_model(self.player1)
        
        self.player1.close()
        self.player2.close()
        
        Log.w(f"\n{'='*80}", level="WARNING")
        Log.w(f"✅ NIVEAU {self.level} TERMINÉ", level="WARNING")
        Log.w(f"Parties jouées: {self.gameNumber}", level="WARNING")
        Log.w(f"Temps écoulé: {self.getElapsedTime(formatted=True)}", level="WARNING")
        Log.w(f"{'='*80}\n", level="WARNING")

    def __print_training_status(self, reason:str):
        """Affiche le statut de l'entraînement"""
        elapsed = self.getElapsedTime(formatted=True)
        
        # Récupérer les métriques récentes
        player_name = self.player1.getName()
        wins = History.getRecords(target=player_name, attribut="win", limit=500)
        losses = History.getRecords(target=player_name, attribut="loss_avg", limit=100)
        epsilons = History.getRecords(target=player_name, attribut="epsilon", limit=1)
        
        win_rate = (sum([1 for w in wins if w == 1]) / len(wins) * 100) if wins else 0
        avg_loss = sum(losses) / len(losses) if losses else 0
        current_epsilon = epsilons[-1] if epsilons else 0
        
        Log.w(f"\n📊 Niveau {self.level} - Partie {self.gameNumber}/{self.gameCount}", level="NOTICE")
        Log.w(f"├─ Win Rate (500): {win_rate:.1f}% {'✅' if win_rate >= 70 else '❌'}", level="NOTICE")
        Log.w(f"├─ Loss moyenne: {avg_loss:.4f}", level="NOTICE")
        Log.w(f"├─ Epsilon: {current_epsilon:.4f}", level="NOTICE")
        Log.w(f"├─ Temps écoulé: {elapsed}", level="NOTICE")
        Log.w(f"└─ Statut: {reason}\n", level="NOTICE")

    def getCurrentGameNumber(self)->int:
        return self.gameNumber
    
    def getCurrentEpoch(self)->int:
        return self.player1.getCurrentEpoch()
    
    def getLastBoard(self)->Board:
        return self.lastBoard
    
    def getElapsedTime(self, formatted:bool=False):
        timestampCurrent = time.time()
        diff = timestampCurrent-self.timestampStart
        if diff < 0 or self.timestampStart == 0:
            diff = 0

        if formatted:
            heures = int(diff // 3600)
            minutes = int((diff % 3600) // 60)
            secondes = int(diff % 60)
            return f"{heures:02d}:{minutes:02d}:{secondes:02d}"
        
        return diff

    def __newGame(self):
        self.gameNumber = self.gameNumber+1

        Log.w("###################################################", level="NOTICE")
        Log.w(f"Start game #{self.gameNumber}", level="NOTICE")

        self.player1.newGame(self.gameNumber)
        self.player2.newGame(self.gameNumber)

        self.currentGame = Game(player1Controller=self.player1, player2Controller=self.player2)
        r, self.lastBoard = self.currentGame.start()

    def __saveStats(self, i:int):
        for a in self.autoSaveStats:
            if i%a["everyEpoch"] == 0:
                Log.w(f"Save stats in file {a['filename']}")
                data = History.getRecords(target=a["target"], attribut=a["attribute"])
                df = pd.DataFrame(data)
                df.to_csv(a["filename"])