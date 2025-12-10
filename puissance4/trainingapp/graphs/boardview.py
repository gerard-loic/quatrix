import plotly.graph_objects as go
import gradio as gr

class BoardViewGraph:
    def __init__(self, name="Plateau de jeu"):
        self.name = name
        self.component = gr.Plot(label=name)
    
    def getComponent(self):
        return gr.Plot(label="TEST")
    
    def build(self, board_state):
        """
        board_state: matrice 6x7 avec 0 (vide), 1 (joueur1), -1 (joueur2)
        """
        if board_state is None:
            board_state = [[0]*7 for _ in range(6)]
        
        fig = go.Figure()
        
        # Préparer les données pour chaque type de jeton
        empty_x, empty_y = [], []
        player1_x, player1_y = [], []
        player2_x, player2_y = [], []
        
        # Parcourir le plateau
        for row in range(6):
            for col in range(7):
                value = board_state[row][col]
                x = col
                y = 5 - row  # Inverser pour que row 0 soit en haut
                
                if value == 0:  # Case vide
                    empty_x.append(x)
                    empty_y.append(y)
                elif value == 1:  # Joueur 1
                    player1_x.append(x)
                    player1_y.append(y)
                else:  # Joueur 2 (-1)
                    player2_x.append(x)
                    player2_y.append(y)
        
        # Ajouter les cases vides
        if empty_x:
            fig.add_trace(go.Scatter(
                x=empty_x,
                y=empty_y,
                mode='markers',
                marker=dict(
                    size=40,
                    color='white',
                    symbol='circle',
                    line=dict(width=3, color='darkblue')
                ),
                name='Vide',
                showlegend=False,
                hoverinfo='skip'
            ))
        
        # Ajouter les jetons joueur 1
        if player1_x:
            fig.add_trace(go.Scatter(
                x=player1_x,
                y=player1_y,
                mode='markers',
                marker=dict(
                    size=40,
                    color='red',
                    symbol='circle',
                    line=dict(width=2, color='darkred')
                ),
                name='Joueur 1',
                showlegend=False,
                hoverinfo='skip'
            ))
        
        # Ajouter les jetons joueur 2
        if player2_x:
            fig.add_trace(go.Scatter(
                x=player2_x,
                y=player2_y,
                mode='markers',
                marker=dict(
                    size=40,
                    color='yellow',
                    symbol='circle',
                    line=dict(width=2, color='orange')
                ),
                name='Joueur 2',
                showlegend=False,
                hoverinfo='skip'
            ))
        
        # Configuration de l'apparence
        fig.update_xaxes(
            range=[-0.5, 6.5],
            showgrid=False,
            zeroline=False,
            showticklabels=True
        )
        
        fig.update_yaxes(
            range=[-0.5, 5.5],
            showgrid=False,
            zeroline=False,
            showticklabels=False
        )
        
        fig.update_layout(
            title=self.name,
            plot_bgcolor='white',
            paper_bgcolor='white',
            margin=dict(l=20, r=20, t=40, b=20),
            height=400,
            xaxis=dict(fixedrange=True),
            yaxis=dict(fixedrange=True, scaleanchor="x", scaleratio=1)
        )
        
        return fig