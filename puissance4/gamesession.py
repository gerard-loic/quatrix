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

class GameSession:
    def __init__(self, player1Controller:Player, player2Controller:Player, gameCount:int=1):
        self.player1 = player1Controller
        self.player2 = player2Controller

        #Numéro de la partie courante
        self.gameNumber = 0
        self.gameCount = gameCount

        #Sauvegarde automatique des statistiques
        self.autoSaveStats = []

        #dernier etatd board de la dernière partie terminée
        self.lastBoard = None

        #Timestamp démarrage
        self.timestampStart = 0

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
            }
        ]


    def play(self):
        self.timestampStart = time.time()

        for i in range(0, self.gameCount):
            self.__newGame()
            self.__saveStats(i)
            #self.__checkStop(i)
            

        self.player1.close()
        self.player2.close()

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
                Log.w(f"Save stats in file {a["filename"]}")
                data = History.getRecords(target=a["target"], attribut=a["attribute"])
                df = pd.DataFrame(data)
                df.to_csv(a["filename"])


    def __checkStop(self, i:int):
        if i % 20 == 0:
            should_stop, reason = self.player1.should_stop_training()

            if should_stop:
                print(f"Training stopped at game {i}: {reason}")
                
                # Sauvegarder le modèle final
                self.player1.save()
                
                # Afficher le statut final
                status = self.player1.get_training_status()
                print(f"Final status: {status}")
                exit()
                
        # Afficher le statut tous les 1000 jeux
        if i % 100 == 0:
            status = self.player1.get_training_status()
            print(f"Game {i} - Status: {status}")