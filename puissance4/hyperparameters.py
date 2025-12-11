#Depreciated
WINSCORE_WEIGHTS = [0, 1, 10, 100, 100, 100, 100]          #Poids utilisé dans le calcul du score par l'environnement pour [0, 1, 2, 3, 4, 5, 6] palets par séquence

GRID_WIDTH = 7                              #Nombre de colonnes
GRID_HEIGHT = 6                             #Nombre de lignes
NBACTIONS = 7                               #Nombre d'actions gérées par le modèle           

FOLDER_MODELS = "models/"                   #Dossier de sauvegarde des modèles
FOLDER_LOGS = "logs/"                       #Dossier de sauvegarde des logs
FOLDER_STATS = "stats/"                      #Dossier de sauvegarde des stats

STATS_FILENAME_FORMAT= "%d%m%Y%H%M%S.log"       #Format du fichier de logs

#Récompenses données par l'environnement
ENV_REWARD_WIN = 1.0
ENV_REWARD_LOSS = -1.0
ENV_REWARD_DRAW = 0.0

ENV_REWARD_3SERIE_OPENED = 0.3
ENV_REWARD_3SERIE_SEMIOPENED = 0.2
ENV_REWARD_3SERIE_DOUBLEMENACE = 0.5
ENV_REWARD_3SERIE_HOLED = 0.1

ENV_REWARD_2SERIE_OPENED = 0.04
ENV_REWARD_2SERIE_SEMIOPENED = 0.02
ENV_REWARD_2SERIE_HOLED = 0.02

ENV_REWARD_POS_LCENTRAL = 0.03
ENV_REWARD_POS_CENTRAL = 0.02
ENV_REWARD_POS_COLALMOSTFULL = -0.05

ENV_REWARD_DEFENSE_3SERIE = 0.5
ENV_REWARD_DEFENSE_2SERIE = 0.03

ENV_REWARD_OPPONENT_3SERIE = -0.5



AI_MODELS_PARAMETERS = {
    "v1" : {
        "REPLAYMEMORY_CAPACITY" : 10000,    #Nombre d'expériences conservées par la mémoire
        "REPLAYMEMORY_NBPLAYED" : 256,      #Nombre d'expériences qu'on rejoue
        "GAMMA" : 0.99,                        #Paramètre Gamma de l'équation de Belman
        "LEARNING_RATE" : 0.001,            #LEARNING RATE
        "LEARNING_RATE_STEP" : 5000,           #Evolution de la learning rate tous les N epochs
        "LEARNING_RATE_GAMMA" : 0.9,            #Paramètre gamma de l'évolution de la learning rate
        "TEMPERATURE" : 0.6,                  #Température du modèle.
        "MEMORY_REWARDS_CAPACITY" : 1000,    #Nombre de scores qu'on garde en mémoire
        "NAME" : "v1",                       #Nom du modèle
        "EPSILON_START" : 1.0,
        "EPSILON_END" : 0.05,
        "EPSILON_DECAY" : 0.9999,   #Atteint le min après environ 1500 parties / 0.99995 pour 3000 / 0.99998 pour 7500
        "EPSILON_ENABLED" : True,
        "TARGET_NETWORK_USE" : True,
        "TARGET_NETWORK_FREQ" : 1000
    }
}

