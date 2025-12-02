class Player:
    def __init__(self, type:str, name:str):
        self.type = type
        self.name = name
        self.playerId = None
        
        #On initialise la dernière récompense obtenue
        self.lastReward = 0

        print(f"Initializing player {self.name} ({self.type})")

    def getType(self)->str:
        return self.type

    def getName(self)->str:
        return self.name
    
    def setPlayerId(self, playerId:int):
        self.playerId = playerId

    def getPlayerId(self)->int:
        return self.playerId

    def getAvgScore(self):
        return 0
    
    def getLastReward(self):
        return self.lastReward
    
    def setReward(self, reward:float):
        self.lastReward = reward