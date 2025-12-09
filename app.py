from puissance4.game import Game
from puissance4.gamesession import GameSession
from puissance4.players.random import RandomPlayer
from puissance4.players.human import HumanPlayer
from puissance4.players.ai import AiPlayer
import puissance4.hyperparameters as hp
from puissance4.board import Board
import numpy as np
from puissance4.players.progressivedummy import ProgressiveDummy
from puissance4.log import Log
from puissance4.transition import TransitionStacker

Log.init()
Log.enableCli()

player1 = AiPlayer(config=hp.AI_MODELS_PARAMETERS["v1"], name="IA")

#player1b = Dummy1Player(name="Dummy")
#player2 = RandomPlayer(name="random")
#player2b = HumanPlayer(name="Me")
#player2c = AiPlayer(config=hp.AI_MODELS_PARAMETERS["v1"], name="IA2")
player2 = ProgressiveDummy(name="dummy", level="easy", adaptativeTrainer=player1)

game = GameSession(player1Controller=player1, player2Controller=player2, gameCount=2)
game.play()


"""

- - - - - - -
- - - - - - O
- X - - - - O
O X - X X X O
O O - X O X X
O O - O X X X



b = np.array([
                [0,   0,   0,   0,   0,   0,   0],
                [0,   0,   0,   0,   0,   0,  -1],
                [0,   1,   0,   0,   0,   0,  -1],
                [-1,  1,   0,   1,   1,   1,  -1],
                [-1, -1,   0,   1,  -1,   1,   1],
                [-1, -1,   0,  -1,   1,   1,   1],
            ])

board = Board(board=b)

scoreJ1 = WinScore(board.getView(player=1))
print(scoreJ1.calcul())


#print(WinScore.harmonizedScore(board=board, player=1))
#print(WinScore.harmonizedScore(board=board, player=-1))

#print(WinScore.getWinner(board=board))
"""