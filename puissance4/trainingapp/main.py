import gradio as gr
import sys
import threading
import time
import plotly.graph_objects as go
from puissance4.gamesession import GameSession
from puissance4.history import History
from puissance4.trainingapp.graphs.score import ScoreGraph
from puissance4.trainingapp.graphs.avgresult import AvgResultGraph
from puissance4.trainingapp.graphs.avgscore import AvgScoreGraph
from puissance4.trainingapp.graphs.result import ResultGraph
from puissance4.trainingapp.graphs.loss import LossGraph
from puissance4.trainingapp.graphs.epsilon import EpsilonGraph
from puissance4.trainingapp.graphs.boardview import BoardViewGraph
from puissance4.trainingapp.graphs.lossavg import LossAvgGraph
from puissance4.board import Board
from puissance4.history import History

sys.path.append('src')

class TrainingApp():
    def __init__(self, gameSession:GameSession):
        self.training_active = False
        self.current_game = 0
        self.training_thread = None
        self.gameSession = gameSession

        self.plots = []

        self.graphScore = ScoreGraph(target="IA", name="Score")
        self.graphScoreAvg = AvgScoreGraph(target="IA", name="Score lissé")
        self.graphResult = ResultGraph(name="Résultat")
        self.graphResultAvg = AvgResultGraph(name="Résultat lissé")
        self.graphLoss = LossGraph(name="Loss", target="IA")
        self.graphLossAvg = LossAvgGraph(name="Loss lissé", target="IA")
        self.graphEpsilon = EpsilonGraph(name="Epsilon greedy", target="IA")

        # Ajout du graphique du plateau
        self.boardGraph = BoardViewGraph(name="État du plateau")

        self.plotsComponents = []
        self.historyPlotsComponents = []

        
        with gr.Blocks(title="Puissance4 IA - suivi d'entraînement") as self.appzInstance:
            with gr.Tabs():
                with gr.TabItem("Entraînement"):
                    
                    with gr.Row():
                        self.start_btn = gr.Button("▶️ Démarrer l'entraînement", variant="primary")
                        
                        self.epoch_display = gr.Number(label="Epoch", value=0, interactive=False, scale=1)
                        self.partie_display = gr.Number(label="Partie", value=0, interactive=False, scale=1)
                        self.timer_display = gr.Textbox(label="Temps écoulé", value="00:00:00", interactive=False, scale=1)
                        
                    with gr.Row(scale=2):
                        with gr.Column():
                            self.graphScoreComponent = self.graphScore.getComponent()
                            self.graphScoreAvgComponent = self.graphScoreAvg.getComponent()
                        with gr.Column():
                            self.graphResultComponent = self.graphResult.getComponent()
                            self.graphResultAvgComponent = self.graphResultAvg.getComponent()
                        with gr.Column():
                            self.graphLossComponent = self.graphLoss.getComponent()
                            self.graphLossAvgComponent = self.graphLossAvg.getComponent()
                        with gr.Column():
                            self.graphEpsilonComponent = self.graphEpsilon.getComponent()
                            self.boardComponent = self.boardGraph.getComponent()

                    
                    # Événements
                    self.start_btn.click(
                        fn=self.start_training,
                        outputs=[self.start_btn]
                    )

                    # Timer caché pour la mise à jour automatique
                    timer = gr.Timer(value=1)  # Mise à jour toutes les 1 seconde

                    # Mise à jour automatique via le timer
                    plotObj = []
                    plotObj.append(self.epoch_display)
                    plotObj.append(self.partie_display)
                    plotObj.append(self.timer_display)
                    plotObj.append(self.graphScoreComponent)
                    plotObj.append(self.graphScoreAvgComponent)
                    plotObj.append(self.graphResultComponent)
                    plotObj.append(self.graphResultAvgComponent)
                    plotObj.append(self.graphLossComponent)
                    plotObj.append(self.graphLossAvgComponent)
                    plotObj.append(self.graphEpsilonComponent)
                    plotObj.append(self.boardComponent)

                    timer.tick(
                        fn=self.update_data,
                        outputs=plotObj
                    )
                with gr.TabItem("Statistiques"):
                    with gr.Row():
                        choices = ["Aucun"] + History.getStatFolders()

                        dropdown = gr.Dropdown(
                            choices=choices,
                            label="Dossier",
                            interactive=True,
                        )

                        
                    with gr.Row():
                        with gr.Column():
                            self.graphScoreHistoryComponent = self.graphResult.getComponent()
                            self.graphScoreAvgHistoryComponent = self.graphResultAvg.getComponent()
                        with gr.Column():
                            self.graphResultHistoryComponent = self.graphResult.getComponent()
                            self.graphResultAvgHistoryComponent = self.graphResultAvg.getComponent()
                    
                    plotObj = []
                    plotObj.append(self.graphScoreHistoryComponent)
                    plotObj.append(self.graphScoreAvgHistoryComponent)
                    plotObj.append(self.graphResultHistoryComponent)
                    plotObj.append(self.graphResultAvgHistoryComponent)

                    dropdown.change(
                        fn=self.on_dropdown_change,
                        inputs=dropdown,
                        outputs=plotObj
                    )
                    self.on_dropdown_change(selected_value="Aucun")

    

    def start_training(self):
        """Démarre l'entraînement dans un thread séparé"""
        self.training_active = True
        self.training_thread = threading.Thread(target=self.training_loop, daemon=True)
        self.training_thread.start()
        
        return (
            gr.Button(interactive=False)  # Désactive le bouton start
        )
    
    def stop_training(self):
        """Arrête l'entraînement"""
        self.training_active = False
        if self.training_thread:
            self.training_thread.join(timeout=2)
        
        return (
            gr.Button(interactive=True),   # Active le bouton start
        )
    
    def training_loop(self):
        """Boucle d'entraînement (à adapter selon votre logique)"""
        self.gameSession.play()
        #self.gameSession.player1.save()

    def update_data(self):
        out = []

        out.append(self.gameSession.getCurrentEpoch())
        out.append(self.gameSession.getCurrentGameNumber())
        out.append(self.gameSession.getElapsedTime(formatted=True))
        out.append(self.graphScore.build())
        out.append(self.graphScoreAvg.build())
        out.append(self.graphResult.build())
        out.append(self.graphResultAvg.build())
        out.append(self.graphLoss.build())
        out.append(self.graphLossAvg.build())
        out.append(self.graphEpsilon.build())

        boardArray = [[0, 0, 0, 0, 0, 0, 0],[0, 0, 0, 0, 0, 0, 0],[0, 0, 0, 0, 0, 0, 0],[0, 0, 0, 0, 0, 0, 0],[0, 0, 0, 0, 0, 0, 0],[0, 0, 0, 0, 0, 0, 0]]
        boardState = self.gameSession.getLastBoard()
        if boardState is not None:
            boardArray = boardState.board
        board = self.boardGraph.build(board_state=boardArray)
        out.append(board)  

        return tuple(out) if len(out) > 1 else out[0]
    

    def start(self) -> None: 
        self.appzInstance.launch()

    def on_dropdown_change(self, selected_value):
        out = []

        # Si "Aucun" est sélectionné, retourner des graphiques vides
        if selected_value == "Aucun":
            empty_fig = go.Figure()
            empty_fig.update_layout(
                title="Aucune statistique sélectionnée",
                xaxis=dict(visible=False),
                yaxis=dict(visible=False),
                annotations=[
                    dict(
                        text="Sélectionnez une option dans le menu déroulant",
                        xref="paper",
                        yref="paper",
                        x=0.5,
                        y=0.5,
                        showarrow=False,
                        font=dict(size=16)
                    )
                ]
            )
            # Retourner le même graphique vide pour tous les composants
            return (empty_fig, empty_fig, empty_fig, empty_fig)

        out.append(self.graphScore.buildHistory(selected_value))
        out.append(self.graphScoreAvg.buildHistory(selected_value))
        out.append(self.graphResult.buildHistory(selected_value))
        out.append(self.graphResultAvg.buildHistory(selected_value))


        if len(out) == 1:
            return out[0]
        else:
            return tuple(out)
        
