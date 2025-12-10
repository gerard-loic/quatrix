from puissance4.players.player import Player
from puissance4.board import Board
import random

class RandomPlayer(Player):
    def __init__(self, name:str):
        super().__init__(type="Random", name=name)

    def play(self, currentBoard:Board, validActions:list):
        super().play(currentBoard=currentBoard, validActions=validActions)
        return random.randrange(0, 7)

