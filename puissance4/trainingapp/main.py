import gradio as gr
import sys
import threading
import time
import plotly.graph_objects as go
from puissance4.gamesession import GameSession
from puissance4.history import History
from puissance4.trainingapp.graphs.playerscore import PlayerScoreGraph
from puissance4.trainingapp.graphs.avgresult import AvgResultGraph
from puissance4.trainingapp.graphs.avgscore import AvgScoreGraph
from puissance4.trainingapp.graphs.result import ResultGraph
from puissance4.trainingapp.graphs.loss import LossGraph
from puissance4.trainingapp.graphs.epsilon import EpsilonGraph
from puissance4.history import History

sys.path.append('src')

class TrainingApp():
    def __init__(self, gameSession:GameSession):
        self.training_active = False
        self.current_game = 0
        self.training_thread = None
        self.gameSession = gameSession

        self.plots = []
        self.plots.append(PlayerScoreGraph(target="IA", name="Scores bruts modèles IA"))
        self.plots.append(AvgResultGraph(name="Résultats"))
        self.plots.append(AvgScoreGraph(target="IA", name="Evolution du score (moyenné)"))
        self.plots.append(ResultGraph(name="Résultats(moyenné)"))
        self.plots.append(LossGraph(name="Loss", target="IA"))
        self.plots.append(EpsilonGraph(name="Epsilon", target="IA"))
        self.plotsComponents = []
        self.historyPlotsComponents = []

        
        with gr.Blocks(title="Puissance4 IA - suivi d'entraînement") as self.appzInstance:
            with gr.Tabs():
                with gr.TabItem("Entraînement"):
                    
                    with gr.Row():
                            self.start_btn = gr.Button("▶️ Démarrer l'entraînement", variant="primary")
                            self.stop_btn = gr.Button("⏹️ Arrêter l'entraînement", variant="stop", interactive=False)
                        
                    with gr.Row(scale=2):
                        with gr.Column():
                            self.plotsComponents.append(self.plots[0].getComponent())
                            self.plotsComponents.append(self.plots[2].getComponent())
                            
                        with gr.Column():
                            self.plotsComponents.append(self.plots[1].getComponent())
                            self.plotsComponents.append(self.plots[3].getComponent())

                        with gr.Column():
                            self.plotsComponents.append(self.plots[4].getComponent())
                            self.plotsComponents.append(self.plots[5].getComponent())
                            #self.plot2 = gr.Plot(label="Évolution des victoires")
                    
                    # Timer caché pour la mise à jour automatique
                    timer = gr.Timer(value=0.5)  # Mise à jour toutes les 1 seconde
                    
                    # Événements
                    self.start_btn.click(
                        fn=self.start_training,
                        outputs=[self.start_btn, self.stop_btn]
                    )
                    
                    self.stop_btn.click(
                        fn=self.stop_training,
                        outputs=[self.start_btn, self.stop_btn]
                    )
                    
                    # Mise à jour automatique via le timer
                    plotObj = []
                    for p in self.plotsComponents:
                        plotObj.append(p)
                    timer.tick(
                        fn=self.update_data,
                        outputs=plotObj
                    )
                with gr.TabItem("Statistiques"):
                    with gr.Row():
                        dropdown = gr.Dropdown(
                            choices=History.getStatFolders(),
                            label="Choisis une option",
                            interactive=True
                        )

                        
                    with gr.Row():
                        with gr.Column():
                            self.historyPlotsComponents.append(self.plots[0].getComponent())
                            self.historyPlotsComponents.append(self.plots[1].getComponent())
                        with gr.Column():
                            self.historyPlotsComponents.append(self.plots[2].getComponent())
                            self.historyPlotsComponents.append(self.plots[3].getComponent())
                    
                    plotObj = []
                    for p in self.historyPlotsComponents:
                        plotObj.append(p)
                    dropdown.change(
                        fn=self.on_dropdown_change,
                        inputs=dropdown,
                        outputs=plotObj
                    )
                    self.on_dropdown_change(selected_value=History.getStatFolders()[0])

    

    def start_training(self):
        """Démarre l'entraînement dans un thread séparé"""
        self.training_active = True
        self.training_thread = threading.Thread(target=self.training_loop, daemon=True)
        self.training_thread.start()
        
        return (
            gr.Button(interactive=False),  # Désactive le bouton start
            gr.Button(interactive=True)    # Active le bouton stop
        )
    
    def stop_training(self):
        """Arrête l'entraînement"""
        self.training_active = False
        if self.training_thread:
            self.training_thread.join(timeout=2)
        
        return (
            gr.Button(interactive=True),   # Active le bouton start
            gr.Button(interactive=False)   # Désactive le bouton stop
        )
    
    def training_loop(self):
        """Boucle d'entraînement (à adapter selon votre logique)"""
        self.gameSession.play()
        #self.gameSession.player1.save()

    
    def update_data(self):
        out = []

        for p in self.plots:
            out.append(p.build())

        if len(out) == 1:
            return out[0]
        else:
            return tuple(out)
    
    def set_data_source(self, data_source):
        """Permet d'injecter votre objet Data"""
        self.data_source = data_source
    
    def start(self) -> None: 
        self.appzInstance.launch()

    def on_dropdown_change(self, selected_value):
        out = []
        out.append(self.plots[0].buildHistory("test2"))
        out.append(self.plots[1].buildHistory("test2"))
        out.append(self.plots[2].buildHistory("test2"))
        out.append(self.plots[3].buildHistory("test2"))

        if len(out) == 1:
            return out[0]
        else:
            return tuple(out)