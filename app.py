from puissance4.game import Game
from puissance4.gamesession import GameSession
from puissance4.players.random import RandomPlayer
from puissance4.players.human import HumanPlayer
from puissance4.players.ai import AiPlayer
import puissance4.hyperparameters as hp
from puissance4.board import Board
import numpy as np
from puissance4.winscore import WinScore
from puissance4.players.dummy1 import Dummy1Player


board1 = Board()
board2 = copy.copy(board1)
board2.update(0,0,1)

print(board1.board)
print(board2.board)

"""
player1 = AiPlayer(config=hp.AI_MODELS_PARAMETERS["v1"], name="IA")
player1b = Dummy1Player(name="Dummy")
player2 = RandomPlayer(name="random")
player2b = HumanPlayer(name="Me")
player2c = AiPlayer(config=hp.AI_MODELS_PARAMETERS["v1"], name="IA2")


game = GameSession(player1Controller=player1, player2Controller=player2b, showGrid=True, gameCount=1)
game.play()

"""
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