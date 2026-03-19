
import sys
sys.path.append('src')
from puissance4.trainingapp.main import TrainingApp
from puissance4.players.ai import AiPlayer
from puissance4.players.random import RandomPlayer
from puissance4.players.dummy1 import Dummy1Player
from puissance4.players.progressivedummy2 import ProgressiveDummy
from puissance4.gamesession import GameSession
from puissance4.gamessessionenhanced import GameSessionEnhanced
import puissance4.hyperparameters as hp
from puissance4.log import Log
from puissance4.models import Conv3Linear2, ModelConfig, Conv3Linear3_Improved


Log.init()
#Log.enableFile()
Log.enableCli()
config = ModelConfig(config=hp.AI_MODELS_PARAMETERS[f"v1-lvl3-eval"])
player1 = AiPlayer(config=config, name="IA", modelClass=Conv3Linear3_Improved, train=False)
player1.load()

player2 = ProgressiveDummy(name="dummy", level=3)
game = GameSessionEnhanced(player1Controller=player1, player2Controller=player2, gameCount=1000, level=4, use_adaptive_episodes=False, save_best_model=False)
game.setAutoSaveStats(target="IA", folderName=f"v1-lvl3-eval", everyEpoch=1000)

appz = TrainingApp(gameSession=game)
appz.start()
