from puissance4.trainingapp.graphs.graph import Graph
from puissance4.history import History
import plotly.graph_objects as go
import puissance4.hyperparameters as hp
import pandas as pd

class AvgScoreGraph(Graph):
    def __init__(self, name:str, target:str):
        super().__init__(name=name)
        self.target = target

    def build(self):
        #Générer les données
        data = History.getRecords(target=self.target, attribut="score_avg", limit=hp.GRAPH_SCOREAVG_VIEW)
        return self.__buildComponent(data, History.count(target=self.target, attribut="score_avg"))
    
    def buildHistory(self, statFolder:str):
        fileName = f"{hp.FOLDER_STATS}/{statFolder}/score-avg.csv"
        data = pd.read_csv(fileName)
        data = data.iloc[:, 1].tolist()

        return self.__buildComponent(data)
    
    def __buildComponent(self, data, nbmax:int=None):
        if nbmax:
            end = nbmax
            start = nbmax-hp.GRAPH_SCOREAVG_VIEW
            if start < 1:
                start = 1
            labels = list(range(start, end + 1))
        else:
            labels = list(range(1, len(data) + 1))
        plot_data = {
            "episode" : labels,
            "reward" : data
        }

        #Préparer le graphique
        """Crée un graphique Plotly à partir des données"""
        fig = go.Figure()
        
        if plot_data and len(plot_data.get("episode", [])) > 0:
            fig.add_trace(go.Scatter(
                x=plot_data["episode"],
                y=plot_data["reward"],
                mode='lines+markers',
                name='Récompense',
                line=dict(color='#2196F3', width=2),
                marker=dict(size=4)
            ))
        
        fig.update_layout(
            title="Récompenses (lissé)",
            xaxis_title="Epoch",
            yaxis_title="Récompense",
            hovermode='x unified',
            template="plotly_white",
            height=400
            
        )

        return fig

