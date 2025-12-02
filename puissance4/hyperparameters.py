WINSCORE_WEIGHTS = [0, 1, 10, 100, 100, 100, 100]          #Poids utilisé dans le calcul du score par l'environnement pour [0, 1, 2, 3, 4, 5, 6] palets par séquence

GRID_WIDTH = 7                              #Nombre de colonnes
GRID_HEIGHT = 6                             #Nombre de lignes
NBACTIONS = 7                               #Nombre d'actions gérées par le modèle           

FOLDER_MODELS = "models/"                   #Dossier de sauvegarde des modèles

#Récompenses données par l'environnement
ENV_REWARD_WIN = 10                         #Récompense en cas de victoire
ENV_REWARD_LOOSE = -10                      #Pénalité en cas de défaite
ENV_REWARD_TIDE = -7                        #Pénalité en cas de d'ex-equo
ENV_REWARD_ACTIONNOTALLOWED = -5            #Pénalité pour choix d'une action non autorisée
ENV_REWARD_RANGE_WINSCORE = [-4, 4]         #Interval de récompenses dépendant du WINSCORE


AI_MODELS_PARAMETERS = {
    "v1" : {
        "REPLAYMEMORY_CAPACITY" : 10000,    #Nombre d'expériences conservées par la mémoire
        "REPLAYMEMORY_NBPLAYED" : 200,      #Nombre d'expériences qu'on rejoue
        "GAMMA" : 0.99,                        #Paramètre Gamma de l'équation de Belman
        "LEARNING_RATE" : 0.0001,            #LEARNING RATE
        "TEMPERATURE" : 1.0,                  #Température du modèle.
        "MEMORY_REWARDS_CAPACITY" : 1000,    #Nombre de scores qu'on garde en mémoire
        "NAME" : "v1"                       #Nom du modèle
    },
     "v2" : {
        "REPLAYMEMORY_CAPACITY" : 10000,    #Nombre d'expériences conservées par la mémoire
        "REPLAYMEMORY_NBPLAYED" : 200,      #Nombre d'expériences qu'on rejoue
        "GAMMA" : 0.99,                        #Paramètre Gamma de l'équation de Belman
        "LEARNING_RATE" : 0.0001,            #LEARNING RATE
        "TEMPERATURE" : 1.0,                  #Température du modèle.
        "MEMORY_REWARDS_CAPACITY" : 1000,    #Nombre de scores qu'on garde en mémoire
        "NAME" : "v2"                       #Nom du modèle
    }
}

