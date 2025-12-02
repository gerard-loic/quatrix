import gradio as gr
import sys
import threading
import time
import plotly.graph_objects as go
from puissance4.gamesession import GameSession
from puissance4.history import History
sys.path.append('src')

class TrainingApp():
    def __init__(self, gameSession:GameSession):
        self.training_active = False
        self.current_game = 0
        self.training_thread = None
        self.gameSession = gameSession
        
        with gr.Blocks(title="Puissance4 IA - suivi d'entraînement") as self.appzInstance:
            gr.Markdown("# 🎮 Entraînement IA Puissance 4")
            
            with gr.Row():
                with gr.Column(scale=1):
                    gr.Markdown("### Contrôles")
                    self.start_btn = gr.Button("▶️ Démarrer l'entraînement", variant="primary")
                    self.stop_btn = gr.Button("⏹️ Arrêter l'entraînement", variant="stop", interactive=False)
                    
                    gr.Markdown("### Statistiques")
                    self.game_number = gr.Number(
                        label="Partie en cours",
                        value=0,
                        interactive=False
                    )
                
                with gr.Column(scale=2):
                    gr.Markdown("### Courbe d'entraînement")
                    self.plot = gr.Plot(label="Évolution des récompenses")
                    gr.Markdown("### Efficacité")
                    self.plot2 = gr.Plot(label="Évolution des victoires")
            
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
            timer.tick(
                fn=self.update_data,
                outputs=[self.game_number, self.plot, self.plot2]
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
        self.gameSession.play(count=500)
        self.gameSession.player1.save()

    
    def create_plot(self, data):
        """Crée un graphique Plotly à partir des données"""
        fig = go.Figure()
        
        if data and len(data.get("episode", [])) > 0:
            fig.add_trace(go.Scatter(
                x=data["episode"],
                y=data["reward"],
                mode='lines+markers',
                name='Récompense',
                line=dict(color='#2196F3', width=2),
                marker=dict(size=4)
            ))
        
        fig.update_layout(
            title="Évolution des récompenses",
            xaxis_title="Épisode",
            yaxis_title="Récompense",
            hovermode='x unified',
            template="plotly_white",
            height=400
        )
        
        return fig
    
    def create_plot2(self, data):
        """Crée un graphique Plotly à partir des données"""
        fig = go.Figure()
        
        if data and len(data.get("episode", [])) > 0:
            fig.add_trace(go.Scatter(
                x=data["episode"],
                y=data["reward"],
                mode='lines+markers',
                name='Résultat',
                line=dict(color='#2196F3', width=2),
                marker=dict(size=4)
            ))
        
        fig.update_layout(
            title="Évolution des victoires",
            xaxis_title="Épisode",
            yaxis_title="Résultat",
            hovermode='x unified',
            template="plotly_white",
            height=400
        )
        
        return fig
    
    def update_data(self):
        #Graph1
        data = History.getScores(target="IA", limit=200)
        labels =list(range(1, len(data) + 1))
        plot_data = {
            "episode" : labels,
            "reward" : data
        }
        plot_fig1 = self.create_plot(plot_data)

        #Graph2
        data2 = History.getWins(target="global", limit=50)
        labels2 =list(range(1, len(data2) + 1))
        plot_data2 = {
            "episode" : labels2,
            "reward" : data2
        }
        plot_fig2 = self.create_plot2(plot_data2)
        return self.current_game, plot_fig1, plot_fig2
    
    def set_data_source(self, data_source):
        """Permet d'injecter votre objet Data"""
        self.data_source = data_source
    
    def start(self) -> None: 
        self.appzInstance.launch()