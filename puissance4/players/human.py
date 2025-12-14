from puissance4.players.player import Player
from puissance4.board import Board
import random

class HumanPlayer(Player):
    def __init__(self, name:str):
        super().__init__(type="Human", name=name)

    def play(self, currentBoard:Board, validActions:list):
        super().play(currentBoard=currentBoard, validActions=validActions)
        while True:
            try:
                valeur = int(input("Colonne jouée (1 à 7)"))
                if 1 <= valeur <= 7:
                    break
                else:
                    print("Erreur : la valeur doit être entre 1 et 7")
            except ValueError:
                print("Erreur : veuillez entrer un nombre entier")

        return valeur-1


class HumanForAppPlayer(Player):
    def __init__(self, name):
        super().__init__(type="HumanForApp", name=name)
        self.played = None

    def play(self, currentBoard:Board, validActions:list):
        super().play(currentBoard=currentBoard, validActions=validActions)
        while self.played is None:
            continue
        return self.played
    
    def setPlayed(self, action:int):
        self.played = action