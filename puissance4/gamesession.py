from puissance4.game import Game
from puissance4.history import History
from puissance4.log import Log
from puissance4.players.player import Player
from puissance4.board import Board
import pandas as pd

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

    def setAutoSaveStats(self, filename:str, target:str, attribute:str, everyEpoch:int=100):
        self.autoSaveStats.append(
            {
                "filename" : filename,
                "target" : target,
                "attribute" : attribute,
                "everyEpoch" : everyEpoch
            }
        )

    def play(self):
        for i in range(0, self.gameCount):
            self.__newGame()
            self.__saveStats(i)

    def getCurrentGameNumber(self)->int:
        return self.gameNumber
    
    def getCurrentEpoch(self)->int:
        return self.player1.getCurrentEpoch()
    
    def getLastBoard(self)->Board:
        return self.lastBoard

    def __newGame(self):
        self.gameNumber = self.gameNumber+1

        Log.w("###################################################", level="NOTICE")
        Log.w(f"Start game #{self.gameNumber}", level="NOTICE")

        self.currentGame = Game(player1Controller=self.player1, player2Controller=self.player2)
        r, self.lastBoard = self.currentGame.start()

    def __saveStats(self, i:int):
        for a in self.autoSaveStats:
            if i%a["everyEpoch"] == 0:
                Log.w(f"Save stats in file {a["filename"]}")
                data = History.getRecords(target=a["target"], attribut=a["attribute"])
                df = pd.DataFrame(data)
                df.to_csv(a["filename"])

