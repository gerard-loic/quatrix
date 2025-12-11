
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


Log.init()
#Log.enableFile()
#Log.enableCli()
config = ModelConfig(config=hp.AI_MODELS_PARAMETERS["v1-easy"])
player1 = AiPlayer(config=config, name="IA", modelClass=Conv3Linear2)
#player1.load()
player1.setAutoSave(everyEpochs=1000)
#player1.load()

#player2 = AiPlayer(config=hp.AI_MODELS_PARAMETERS["v1"], name="IA2")
#player2 = RandomPlayer(name="random")
#player2 = Dummy1Player(name="dummy")
player2 = ProgressiveDummy(name="dummy", level="easy")
game = GameSession(player1Controller=player1, player2Controller=player2, gameCount=50)
game.setAutoSaveStats(target="IA", folderName="train20000", everyEpoch=1000)

appz = TrainingApp(gameSession=game)
appz.start()

#player1.save()