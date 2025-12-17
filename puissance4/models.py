import torch.nn as nn
import puissance4.hyperparameters as hp
import torch.nn.functional as F


class ModelConfig:
    def __init__(self, config:dict):
        self.REPLAYMEMORY_CAPACITY = config["REPLAYMEMORY_CAPACITY"]
        self.REPLAYMEMORY_NBPLAYED = config["REPLAYMEMORY_NBPLAYED"]
        self.GAMMA = config["GAMMA"]
        self.LEARNING_RATE = config["LEARNING_RATE"]
        self.LEARNING_RATE_STEP = config.get("LEARNING_RATE_STEP")
        self.LEARNING_RATE_GAMMA = config.get("LEARNING_RATE_GAMMA")
        self.TEMPERATURE = config["TEMPERATURE"]
        self.MEMORY_REWARDS_CAPACITY = config["MEMORY_REWARDS_CAPACITY"]
        self.NAME = config["NAME"]

        #Configuration pour epsylon greedy
        self.EPSILON_START = config.get("EPSILON_START")
        self.EPSILON_END = config.get("EPSILON_END")
        self.EPSILON_DECAY = config.get("EPSILON_DECAY")
        self.EPSILON_ENABLED = config.get("EPSILON_ENABLED")

        #Target network
        self.TARGET_NETWORK_USE = config.get("TARGET_NETWORK_USE")
        self.TARGET_NETWORK_FREQ = config.get("TARGET_NETWORK_FREQ")


#Modèle
class Conv3Linear2(nn.Module):
    def __init__(self, config:ModelConfig):
        #Constructeur du parent
        super(Conv3Linear2, self).__init__()

        #Sauvegarde configuration
        self.config = config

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


class Conv3Linear3_Improved(nn.Module):
    """
    Version améliorée du modèle original avec:
    - Dropout(0.3) pour éviter l'overfitting
    - Couche FC intermédiaire (moins de compression)
    - Meilleure régularisation
    
    Utilisation:
    - Remplace Conv3Linear2 à partir du niveau 4
    - Changement minimal dans le code
    - Gain de performance sans compliquer
    """
    
    def __init__(self, config):
        super(Conv3Linear3_Improved, self).__init__()
        self.config = config
        
        # Couches convolutionnelles (identiques à l'original)
        self.conv1 = nn.Conv2d(2, 128, kernel_size=3, padding=1)
        self.bn1 = nn.BatchNorm2d(128)
        
        self.conv2 = nn.Conv2d(128, 128, kernel_size=3, padding=1)
        self.bn2 = nn.BatchNorm2d(128)
        
        self.conv3 = nn.Conv2d(128, 256, kernel_size=3, padding=1)
        self.bn3 = nn.BatchNorm2d(256)
        
        # ✨ AMÉLIORATION: 3 couches FC au lieu de 2
        # Compression progressive: 10752 → 2048 → 512 → 7
        self.fc1 = nn.Linear(256 * 6 * 7, 2048)
        self.fc2 = nn.Linear(2048, 512)
        self.fc3 = nn.Linear(512, hp.NBACTIONS)
        
        # ✨ AMÉLIORATION: Dropout pour régularisation
        self.dropout = nn.Dropout(0.3)
    
    def forward(self, state):
        # Convolutions (identiques)
        x = F.relu(self.bn1(self.conv1(state)))
        x = F.relu(self.bn2(self.conv2(x)))
        x = F.relu(self.bn3(self.conv3(x)))
        
        # Flatten
        x = x.view(x.size(0), -1)
        
        # ✨ Fully connected avec dropout
        x = F.relu(self.fc1(x))
        x = self.dropout(x)  # Dropout après fc1
        
        x = F.relu(self.fc2(x))
        x = self.dropout(x)  # Dropout après fc2
        
        q_values = self.fc3(x)  # Pas de ReLU ici (Q-values)
        
        return q_values
    


# ============================================================================
# MODÈLE 2 : Conv4LinearResNet (AVANCÉ pour niveaux 7-10)
# ============================================================================

class Conv4LinearResNet(nn.Module):
    """
    Architecture ResNet-style avec:
    - 4 couches convolutionnelles
    - Skip connections (résidual connections)
    - Receptive field plus large (9x9)
    - Meilleure stabilité des gradients
    
    Utilisation:
    - Pour niveaux difficiles (7-10)
    - Seulement si problèmes de convergence
    - Plus complexe mais plus stable
    """
    
    def __init__(self, config):
        super(Conv4LinearResNet, self).__init__()
        self.config = config
        
        # Première couche d'expansion
        self.conv1 = nn.Conv2d(2, 128, kernel_size=3, padding=1)
        self.bn1 = nn.BatchNorm2d(128)
        
        # ✨ Blocs résiduels (128 → 128)
        self.conv2 = nn.Conv2d(128, 128, kernel_size=3, padding=1)
        self.bn2 = nn.BatchNorm2d(128)
        
        self.conv3 = nn.Conv2d(128, 128, kernel_size=3, padding=1)
        self.bn3 = nn.BatchNorm2d(128)
        
        # Expansion finale (128 → 256)
        self.conv4 = nn.Conv2d(128, 256, kernel_size=3, padding=1)
        self.bn4 = nn.BatchNorm2d(256)
        
        # Fully connected
        self.fc1 = nn.Linear(256 * 6 * 7, 1024)
        self.fc2 = nn.Linear(1024, hp.NBACTIONS)
        
        self.dropout = nn.Dropout(0.3)
    
    def forward(self, state):
        # Première conv
        x = F.relu(self.bn1(self.conv1(state)))
        
        # ✨ Bloc résiduel avec skip connection
        identity = x  # Sauvegarder pour skip connection
        
        x = F.relu(self.bn2(self.conv2(x)))
        x = self.bn3(self.conv3(x))
        
        x = F.relu(x + identity)  # ← Skip connection !
        
        # Expansion finale
        x = F.relu(self.bn4(self.conv4(x)))
        
        # Flatten et FC
        x = x.view(x.size(0), -1)
        x = F.relu(self.fc1(x))
        x = self.dropout(x)
        q_values = self.fc2(x)
        
        return q_values