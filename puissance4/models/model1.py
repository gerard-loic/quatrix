import torch.nn as nn
import puissance4.hyperparameters as hp
import torch.nn.functional as F
from puissance4.models.modelconfig import ModelConfig


#Modèle
class NetworkModel1(nn.Module):
    def __init__(self, modelConfig:ModelConfig):
        #Constructeur du parent
        super(NetworkModel1, self).__init__()

        #Sauvegarde configuration
        self.config = modelConfig

        # Préserver les dimensions avec padding='same'
        # (2, 6, 7) → (128, 6, 7)
        self.conv1 = nn.Conv2d(2, 128, kernel_size=3, padding=1)
        self.bn1 = nn.BatchNorm2d(128)
        
        # (128, 6, 7) → (128, 6, 7)
        self.conv2 = nn.Conv2d(128, 128, kernel_size=3, padding=1)
        self.bn2 = nn.BatchNorm2d(128)
        
        # (128, 6, 7) → (256, 6, 7)
        self.conv3 = nn.Conv2d(128, 256, kernel_size=3, padding=1)
        self.bn3 = nn.BatchNorm2d(256)
        
        # Couches fully connected
        self.fc1 = nn.Linear(256 * 6 * 7, 512)
        self.fc2 = nn.Linear(512, hp.NBACTIONS)

    #Active le rséeau, fait la propagation en avant ,fait une prédiction et retourne les Q 
    #state : etat de l'environnement, permettant d'avoir une prédiction.
    def forward(self, state):
        x = F.relu(self.bn1(self.conv1(state)))
        x = F.relu(self.bn2(self.conv2(x)))
        x = F.relu(self.bn3(self.conv3(x)))
        
        x = x.view(x.size(0), -1)
        x = F.relu(self.fc1(x))
        q_values = self.fc2(x)
        
        return q_values
        
        #Puis dans la couche finale (pas de ReLU pour la fin)
        #Les Q-values représentent l'utilité estimée de chaque action. Elles peuvent être négatives 
        # (action mauvaise) ou positives (action bonne). Si tu appliques ReLU, toutes les valeurs 
        # négatives deviennent 0, ce qui fausse complètement l'apprentissage ! 
        # Le réseau ne pourrait plus distinguer entre "action moyennement bonne" et "action catastrophique".