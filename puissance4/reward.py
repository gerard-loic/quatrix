class RewardStacker:
    #Met une transition en attente
    @staticmethod
    def stack(target:str, state, action:int, nextState):
        RewardStacker.init(target=target)
        RewardStacker.data[target].append(Reward(target=target, state=state, action=action, nextState=nextState))

    @staticmethod
    def init(target:str):
        if not hasattr(RewardStacker, 'data'):
            RewardStacker.data = {}
        if not target in RewardStacker.data:
            RewardStacker.data[target] = []



class Reward:
    def __init__(self, target:str, state, action:int, nextState):
        self.target = target
        self.state = state
        self.action = action
        self.nextState = nextState