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
    def getRecords(target:str, attribut:str, limit:int=None)->list:
        if not hasattr(History, 'data'):
            return []
        if not target in History.data:
            return []
        if not attribut in History.data[target]:
            return []
        return History.data[target][attribut][-limit:] if limit is not None else History.data[target][attribut]
    