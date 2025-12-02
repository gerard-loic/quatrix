from puissance4.game import Game

class GameSession:
    def __init__(self, player1Controller, player2Controller, showGrid:bool=False, gameCount:int=1):
        self.player1 = player1Controller
        self.player2 = player2Controller

        #Numéro de la partie courante
        self.gameNumber = 0
        self.showGrid = showGrid
        self.gameCount = gameCount

    def play(self):
        for i in range(0, self.gameCount):
            self.__newGame()

    def __newGame(self):
        self.gameNumber = self.gameNumber+1

        print(f"###################################################")
        print(f"Start game #{self.gameNumber}")
        self.currentGame = Game(player1Controller=self.player1, player2Controller=self.player2, showGrid=self.showGrid)
        r = self.currentGame.start()
