import torch
from puissance4.log import Log

class Transition:
    def __init__(self, target:str, state, action:int, nextState):
        self.target = target
        self.state = state
        self.action = action
        self.nextState = nextState
        self.reward = None

    def setReward(self, reward:float):
        self.reward = reward

    def getTuple(self)->tuple:
        return (
            self.state,
            self.nextState,
            torch.LongTensor([int(self.action)]),
            torch.Tensor([self.reward])
        )


class TransitionStacker:
    #Met une transition en attente
    @staticmethod
    def stack(target:str, state, action:int, nextState):
        TransitionStacker.addTarget(target=target)
        TransitionStacker.data[target].append(Transition(target=target, state=state, action=action, nextState=nextState))

    @staticmethod
    def unpile(target:str, reward:float)->Transition:
        TransitionStacker.addTarget(target=target)
        if len(TransitionStacker.data[target]) != 1:
            Log.w(f"Pile de transitions ({target}) en attente d'une longueur différente de 1", level="ERROR")
            raise Exception(f"Pile de transitions ({target}) en attente d'une longueur différente de 1")
        
        transition = TransitionStacker.data[target].pop(0)
        transition.setReward(reward=reward)

        return transition

    @staticmethod
    def addTarget(target:str):
        if not hasattr(TransitionStacker, 'data'):
            TransitionStacker.data = {}
        if not target in TransitionStacker.data:
            TransitionStacker.data[target] = []

    @staticmethod
    def init():
        TransitionStacker.data = {}