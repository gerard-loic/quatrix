from flask import Flask, render_template, request, jsonify, Response
from puissance4.log import Log
from puissance4.players.ai import AiPlayer
from puissance4.models import Conv3Linear2, ModelConfig
from puissance4.players.human import HumanForAppPlayer
from puissance4.gamesession import GameSession
import puissance4.hyperparameters as hp
import threading

#Gestion des logs
Log.init()
Log.enableCli()

#Chargement du modèle
config = ModelConfig(config=hp.AI_MODELS_PARAMETERS["v1-easy-test"])
player1 = AiPlayer(config=config, name="IA", modelClass=Conv3Linear2, train=False)
player1.load()

player2 = HumanForAppPlayer(name="Human")

game = None
thread = None


def startGame():
    global game
    game = GameSession(player1Controller=player1, player2Controller=player2, gameCount=1)
    game.play()


app = Flask("Quadrix")

@app.route('/')
def index():
    return render_template('board.html')

@app.route('/game', methods=["POST"])
def post_game():
    global thread
    thread = threading.Thread(target=startGame)
    thread.start()

    return jsonify({'success': True})

@app.route('/game')
def get_game():
    global game
    board = game.getLastBoard()
    print(board)

    return jsonify({'board': [0]})

if __name__ == '__main__':
    # Accessible depuis Windows sur http://localhost:5000
    app.run(host='0.0.0.0', port=5000, debug=True)
