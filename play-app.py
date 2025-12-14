
import sys
sys.path.append('src')
from puissance4.trainingapp.main import TrainingApp
from puissance4.players.ai import AiPlayer
from puissance4.players.random import RandomPlayer
from puissance4.players.dummy1 import Dummy1Player
from puissance4.players.progressivedummy import ProgressiveDummy
from puissance4.gamesession import GameSession
import puissance4.hyperparameters as hp
from puissance4.log import Log
from puissance4.models import Conv3Linear2, ModelConfig
from puissance4.players.human import HumanPlayer


Log.init()
Log.enableCli()
config = ModelConfig(config=hp.AI_MODELS_PARAMETERS["v1-easy-test"])
player1 = AiPlayer(config=config, name="IA", modelClass=Conv3Linear2)
player1.load()

player2 = HumanPlayer(name="Me")
game = GameSession(player1Controller=player1, player2Controller=player2, gameCount=1)
game.play()

