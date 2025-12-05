from puissance4.board import Board, BoardHistory
from puissance4.players.human import HumanPlayer
from puissance4.reward import RewardCalculator
import numpy as np

p1 = HumanPlayer(name="P1")
p1.setPlayerId(1)
p2 = HumanPlayer(name="P2")
p2.setPlayerId(-1)

BoardHistory.init()

iboard = np.array([
                [0,  0,  0,  0,  0,  0,  0],
                [0,  0,  0,  0,  0,  0,  0],
                [0,  0,  0,  0,  0,  0,  0],
                [0,  0,  0,  0,  0,  0,  0],
                [0,  0,  0,  0,  0,  0,  0],
                [1,  0,  1,  1,  1,  0,  0],
])

#S0
board = Board(board=iboard, initial=True)

#S1 - P1 joue (A1)
board.update(player=p1, opponent=p2, x=0, y=4)

#S2 - P2 joue (A2)
board.update(player=p2, opponent=p1, x=6, y=5)

#S3 - P1 joue (A3)
board.update(player=p1, opponent=p2, x=5, y=5)

print(BoardHistory.get(-1).board)
print(BoardHistory.get(-1).board.printBoard())

#On calcule le score pour P2 de A2(S2,S3)
r = RewardCalculator(
    player=p2,
    currentBoard=BoardHistory.get(-1),
    lastBoard=BoardHistory.get(-2)
)
r.getReward()
