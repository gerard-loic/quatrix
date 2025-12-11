from puissance4.trainingapp.graphs.graph import Graph
from puissance4.history import History
import plotly.graph_objects as go
import puissance4.hyperparameters as hp
import pandas as pd

class AvgResultGraph(Graph):
    def __init__(self, name:str):
        super().__init__(name=name)

    def build(self):
        #Générer les données
        data = History.getRecords(target="global", attribut="win_avg", limit=hp.GRAPH_RESULTAVG_VIEW)
        return self.__buildComponent(data, History.count(target="global", attribut="win_avg"))
        

    def buildHistory(self, statFolder:str):
        fileName = f"{hp.FOLDER_STATS}/{statFolder}/result-avg.csv"
        data = pd.read_csv(fileName)
        data = data.iloc[:, 1].tolist()

        return self.__buildComponent(data)

    def __buildComponent(self, data, nbmax:int=None):
        if nbmax:
            end = nbmax
            start = nbmax-hp.GRAPH_RESULTAVG_VIEW
            if start < 1:
                start = 1
            labels = list(range(start, end + 1))
        else:
            labels = list(range(1, len(data) + 1))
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
                name='Résultat',
                line=dict(color='#2196F3', width=2),
                marker=dict(size=4)
            ))
        
        fig.update_layout(
            title="Résultat (lissé)",
            xaxis_title="Partie",
            yaxis_title="Résultat",
            yaxis=dict(range=[-1, 1]),
            hovermode='x unified',
            template="plotly_white",
            height=400,
            shapes=[
                # Zone verte (au-dessus de 0)
                dict(
                    type="rect",
                    xref="paper",
                    yref="y",
                    x0=0,
                    y0=0,
                    x1=1,
                    y1=1,
                    fillcolor="lightgreen",
                    opacity=0.2,
                    layer="below",
                    line_width=0,
                ),
                # Zone rouge (en-dessous de 0)
                dict(
                    type="rect",
                    xref="paper",
                    yref="y",
                    x0=0,
                    y0=-1,
                    x1=1,
                    y1=0,
                    fillcolor="lightcoral",
                    opacity=0.2,
                    layer="below",
                    line_width=0,
                )
            ]
        )

        return fig

