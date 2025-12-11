import puissance4.hyperparameters as hp
from pathlib import Path

class History:

    @staticmethod
    def record(target:str, attribut:str, value):
        if not hasattr(History, 'data'):
            History.data = {}
        if not target in History.data:
            History.data[target] = {}
        if not attribut in History.data[target]:
            History.data[target][attribut] = []
        History.data[target][attribut].append(value)

    @staticmethod
    def count(target:str, attribut:str):
        if not hasattr(History, 'data'):
            return 0
        if not target in History.data:
            return 0
        if not attribut in History.data[target]:
            return 0
        return len(History.data[target][attribut])

    @staticmethod
    def getRecords(target:str, attribut:str, limit:int=None)->list:
        if not hasattr(History, 'data'):
            return []
        if not target in History.data:
            return []
        if not attribut in History.data[target]:
            return []
        return History.data[target][attribut][-limit:] if limit is not None else History.data[target][attribut]
    
    @staticmethod
    def getStatFolders()->list:
        repertoire = Path(hp.FOLDER_STATS)

        out = []
        # Tous les fichiers 
        for fichier in repertoire.iterdir(): 
            if not fichier.is_file():
                out.append(fichier.name)

        return out