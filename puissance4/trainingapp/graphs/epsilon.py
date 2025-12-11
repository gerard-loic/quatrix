from puissance4.trainingapp.graphs.graph import Graph
from puissance4.history import History
import plotly.graph_objects as go
import puissance4.hyperparameters as hp
import pandas as pd

class EpsilonGraph(Graph):
    def __init__(self, name:str, target:str):
        super().__init__(name=name)
        self.target = target

    def build(self):
        #Générer les données
        data = History.getRecords(target=self.target, attribut="epsilon", limit=100)
        labels = History.getRecords(target=self.target, attribut="epsilon-epoch", limit=100)
        return self.__buildComponent(data, labels)
    
    def buildHistory(self, statFolder:str):
        fileName = f"{hp.FOLDER_STATS}/{statFolder}/epsilon.csv"
        data = pd.read_csv(fileName)
        data = data.iloc[:, 1].tolist()

        return self.__buildComponent(data)

    def __buildComponent(self, data, labels):
        plot_data = {
            "episode" : labels,
            "value" : data
        }

        #Préparer le graphique
        """Crée un graphique Plotly à partir des données"""
        fig = go.Figure()
        
        if plot_data and len(plot_data.get("episode", [])) > 0:
            fig.add_trace(go.Scatter(
                x=plot_data["episode"],
                y=plot_data["value"],
                mode='lines+markers',
                name='Epsilon greedy',
                line=dict(color='#2196F3', width=2),
                marker=dict(size=4)
            ))
        
        fig.update_layout(
            title="Epsilon",
            xaxis_title="Etape",
            yaxis_title="Epsilon",
            xaxis=dict(range=[1, None]),
            hovermode='x unified',
            template="plotly_white",
            height=400
        )

        return fig