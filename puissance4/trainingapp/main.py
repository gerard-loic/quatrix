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
        self.plotsComponents = []

        
        with gr.Blocks(title="Puissance4 IA - suivi d'entraînement") as self.appzInstance:
            gr.Markdown("# 🎮 Entraînement IA Puissance 4")
            
            with gr.Row():
                    self.start_btn = gr.Button("▶️ Démarrer l'entraînement", variant="primary")
                    self.stop_btn = gr.Button("⏹️ Arrêter l'entraînement", variant="stop", interactive=False)
                
            with gr.Row(scale=2):
                with gr.Column():
                    gr.Markdown("### Courbe d'entraînement")
                    self.plotsComponents.append(self.plots[0].getComponent())
                    self.plotsComponents.append(self.plots[2].getComponent())
                with gr.Column():
                    gr.Markdown("### Efficacité")
                    self.plotsComponents.append(self.plots[1].getComponent())
                    self.plotsComponents.append(self.plots[3].getComponent())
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