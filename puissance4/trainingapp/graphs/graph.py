import gradio as gr

class Graph:
    def __init__(self, name:str):
        self.name = name

    def getComponent(self):
        return gr.Plot(label=self.name)