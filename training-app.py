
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

Log.init()
Log.enableFile()
#Log.enableCli()

player1 = AiPlayer(config=hp.AI_MODELS_PARAMETERS["v1"], name="IA")
#player1.load()
#player1.setAutoSave(everyEpochs=100)
#player1.load()

#player2 = AiPlayer(config=hp.AI_MODELS_PARAMETERS["v1"], name="IA2")
#player2 = RandomPlayer(name="random")
#player2 = Dummy1Player(name="dummy")
player2 = ProgressiveDummy(name="dummy", level="easy", adaptativeTrainer=player1)
game = GameSession(player1Controller=player1, player2Controller=player2, gameCount=2000)


#game.setAutoSaveStats(filename="stats/scores.csv", target="IA", attribute="score", everyEpoch=2)
#game.setAutoSaveStats(filename="stats/scores-avg.csv", target="IA", attribute="score_moyen", everyEpoch=2)
#game.setAutoSaveStats(filename="stats/results.csv", target="global", attribute="win", everyEpoch=2)
#game.setAutoSaveStats(filename="stats/results-avg.csv", target="global", attribute="win_avg", everyEpoch=2)

appz = TrainingApp(gameSession=game)
appz.start()

#player1.save()