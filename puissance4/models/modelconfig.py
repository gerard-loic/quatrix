#Configuration
class ModelConfig:
    def __init__(self, config:dict):
        self.REPLAYMEMORY_CAPACITY = config["REPLAYMEMORY_CAPACITY"]
        self.REPLAYMEMORY_NBPLAYED = config["REPLAYMEMORY_NBPLAYED"]
        self.GAMMA = config["GAMMA"]
        self.LEARNING_RATE = config["LEARNING_RATE"]
        self.TEMPERATURE = config["TEMPERATURE"]
        self.MEMORY_REWARDS_CAPACITY = config["MEMORY_REWARDS_CAPACITY"]
        self.NAME = config["NAME"]