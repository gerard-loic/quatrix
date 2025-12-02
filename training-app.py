
import sys
sys.path.append('src')
from puissance4.trainingapp import TrainingApp
from puissance4.players.ai import AiPlayer
from puissance4.players.random import RandomPlayer
from puissance4.gamesession import GameSession
import puissance4.hyperparameters as hp

player1 = AiPlayer(config=hp.AI_MODELS_PARAMETERS["v1"], name="IA")
#player2 = AiPlayer(config=hp.AI_MODELS_PARAMETERS["v1"], name="IA2")
player2 = RandomPlayer(name="random")
game = GameSession(player1Controller=player1, player2Controller=player2, gameCount=10)

appz = TrainingApp(gameSession=game)
appz.start()