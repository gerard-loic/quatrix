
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


#Parametres d'affichage des graph
GRAPH_SCOREAVG_VIEW = 100
GRAPH_SCORE_VIEW = 100
GRAPH_RESULT_VIEW = 50
GRAPH_RESULTAVG_NB = 100
GRAPH_RESULTAVG_VIEW = 50
GRAPH_LOSS_VIEW = 100
GRAPH_LOSSAVG_VIEW = 100
GRAPH_LOSSAVG_NB = 100

#Plan d'entrainement : 
#v1-easy : 15000 à 20000 parties
#v1-medium : 20000 à 30000 parties
#v1-strong : 30000 à 50000 parties

AI_MODELS_PARAMETERS = {
    "v1-easy" : {
        "REPLAYMEMORY_CAPACITY" : 15000,    #Nombre d'expériences conservées par la mémoire (plus grande capacité pour exploration max)
        "REPLAYMEMORY_NBPLAYED" : 128,      #Nombre d'expériences qu'on rejoue - batch plus petit au début
        "GAMMA" : 0.95,                        #Paramètre Gamma de l'équation de Belman
        "LEARNING_RATE" : 0.001,            #LEARNING RATE
        "LEARNING_RATE_STEP" : 8000,           #Evolution de la learning rate tous les N epochs. Décroissance plus tardive
        "LEARNING_RATE_GAMMA" : 0.95,            #Paramètre gamma de l'évolution de la learning rate
        "TEMPERATURE" : 0.6,                  #Température du modèle.
        "MEMORY_REWARDS_CAPACITY" : 1000,    #Nombre de scores qu'on garde en mémoire
        "NAME" : "v1-easy",                       #Nom du modèle
        "EPSILON_START" : 1.0,
        "EPSILON_END" : 0.15,
        "EPSILON_DECAY" : 0.9997,   #Décroit sur environ 10000 parties
        "EPSILON_ENABLED" : True,
        "TARGET_NETWORK_USE" : True,
        "TARGET_NETWORK_FREQ" : 1500
    },
    "v1-easy-test" : {
        "REPLAYMEMORY_CAPACITY" : 15000,    #Nombre d'expériences conservées par la mémoire (plus grande capacité pour exploration max)
        "REPLAYMEMORY_NBPLAYED" : 128,      #Nombre d'expériences qu'on rejoue - batch plus petit au début
        "GAMMA" : 0,                        #Paramètre Gamma de l'équation de Belman
        "LEARNING_RATE" : 0,            #LEARNING RATE
        "LEARNING_RATE_STEP" : 8000,           #Evolution de la learning rate tous les N epochs. Décroissance plus tardive
        "LEARNING_RATE_GAMMA" : 0.95,            #Paramètre gamma de l'évolution de la learning rate
        "TEMPERATURE" : 0,                  #Température du modèle.
        "MEMORY_REWARDS_CAPACITY" : 1000,    #Nombre de scores qu'on garde en mémoire
        "NAME" : "v1-easy",                       #Nom du modèle
        "EPSILON_START" : 0,
        "EPSILON_END" : 0,
        "EPSILON_DECAY" : 0,   #Décroit sur environ 10000 parties
        "EPSILON_ENABLED" : True,
        "TARGET_NETWORK_USE" : True,
        "TARGET_NETWORK_FREQ" : 1500
    },
    "v1-medium" : {
        "REPLAYMEMORY_CAPACITY" : 20000,    #Nombre d'expériences conservées par la mémoire (plus grande capacité pour exploration max)
        "REPLAYMEMORY_NBPLAYED" : 256,      #Nombre d'expériences qu'on rejoue - batch standard
        "GAMMA" : 0.98,                        #Paramètre Gamma de l'équation de Belman - plus d'anticipation
        "LEARNING_RATE" : 0.0005,            #LEARNING RATE (réduite = affinage)
        "LEARNING_RATE_STEP" : 5000,           #Evolution de la learning rate tous les N epochs.
        "LEARNING_RATE_GAMMA" : 0.92,            #Paramètre gamma de l'évolution de la learning rate
        "TEMPERATURE" : 0.6,                  #Température du modèle.
        "MEMORY_REWARDS_CAPACITY" : 1500,    #Nombre de scores qu'on garde en mémoire
        "NAME" : "v1-medium",                       #Nom du modèle
        "EPSILON_START" : 0.3,
        "EPSILON_END" : 0.05,
        "EPSILON_DECAY" : 0.99985,   #Décroit sur environ 15000 parties
        "EPSILON_ENABLED" : True,
        "TARGET_NETWORK_USE" : True,
        "TARGET_NETWORK_FREQ" : 1000
    },
    "v1-strong" : {
        "REPLAYMEMORY_CAPACITY" : 25000,    #Nombre d'expériences conservées par la mémoire - mémoire max
        "REPLAYMEMORY_NBPLAYED" : 256,      #Nombre d'expériences qu'on rejoue - batch standard
        "GAMMA" : 0.99,                        #Paramètre Gamma de l'équation de Belman - Vision long terme optimale
        "LEARNING_RATE" : 0.0002,            #LEARNING RATE (très fine)
        "LEARNING_RATE_STEP" : 3000,           #Evolution de la learning rate tous les N epochs.
        "LEARNING_RATE_GAMMA" : 0.9,            #Paramètre gamma de l'évolution de la learning rate
        "TEMPERATURE" : 0.6,                  #Température du modèle.
        "MEMORY_REWARDS_CAPACITY" : 2000,    #Nombre de scores qu'on garde en mémoire
        "NAME" : "v1-strong",                       #Nom du modèle
        "EPSILON_START" : 0.10,
        "EPSILON_END" : 0.15,
        "EPSILON_DECAY" : 0.9999,   
        "EPSILON_ENABLED" : True,
        "TARGET_NETWORK_USE" : True,
        "TARGET_NETWORK_FREQ" : 800
    },
    "v1-strong-direct" : {
        "REPLAYMEMORY_CAPACITY" : 15000,    #Nombre d'expériences conservées par la mémoire - mémoire max
        "REPLAYMEMORY_NBPLAYED" : 256,      #Nombre d'expériences qu'on rejoue - batch standard
        "GAMMA" : 0.95,                        #Paramètre Gamma de l'équation de Belman - Vision long terme optimale
        "LEARNING_RATE" : 0.001,            #LEARNING RATE (très fine)
        "LEARNING_RATE_STEP" : 8000,           #Evolution de la learning rate tous les N epochs.
        "LEARNING_RATE_GAMMA" : 0.95,            #Paramètre gamma de l'évolution de la learning rate
        "TEMPERATURE" : 0.6,                  #Température du modèle.
        "MEMORY_REWARDS_CAPACITY" : 1000,    #Nombre de scores qu'on garde en mémoire
        "NAME" : "v1-strong-direct",                       #Nom du modèle
        "EPSILON_START" : 1,
        "EPSILON_END" : 0.01,
        "EPSILON_DECAY" : 0.99985,   
        "EPSILON_ENABLED" : True,
        "TARGET_NETWORK_USE" : True,
        "TARGET_NETWORK_FREQ" : 1500
    }
}

"""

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
"""

