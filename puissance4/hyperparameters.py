WINSCORE_WEIGHTS = [0, 1, 10, 100, 100, 100, 100]          #Poids utilisé dans le calcul du score par l'environnement pour [0, 1, 2, 3, 4, 5, 6] palets par séquence

GRID_WIDTH = 7                              #Nombre de colonnes
GRID_HEIGHT = 6                             #Nombre de lignes
NBACTIONS = 7                               #Nombre d'actions gérées par le modèle           

FOLDER_MODELS = "models/"                   #Dossier de sauvegarde des modèles

#Récompenses données par l'environnement
ENV_REWARD_WIN = 70                         #Récompense en cas de victoire
ENV_REWARD_LOSS = -60                      #Pénalité en cas de défaite
ENV_REWARD_DRAW = 0                         #Récompense en cas d'ex equo

ENV_REWARD_3SERIE_OPENED = 30                      #Récompense pour faire une série de 3 ouverte
ENV_REWARD_3SERIE_SEMIOPENED = 20                      #Récompense pour faire une série de 3 semi-ouverte
ENV_REWARD_3SERIE_DOUBLEMENACE = 50                 #Récompense pour double menace
ENV_REWARD_3SERIE_HOLED = 10                       #Rcompense pour faire une série de trois avec un trou au milieu

ENV_REWARD_2SERIE_OPENED = 4                      #Récompense pour faire une série de 2 ouverte
ENV_REWARD_2SERIE_SEMIOPENED = 2                     #Récompense pour faire une série de 2 semi-ouverte
ENV_REWARD_2SERIE_HOLED = 2                        #Rcompense pour faire une série de deux avec un trou au milieu

ENV_REWARD_POS_LCENTRAL = 3                  #Récompense pour positionnement sur les colonnes centrales 2 et 4
ENV_REWARD_POS_CENTRAL = 2                  #Récompense pour positionnement sur LA colonne centrale
ENV_REWARD_POS_COLALMOSTFULL = -5           #Pénalité pour colonne presque pleine

ENV_REWARD_DEFENSE_3SERIE = 50              #Récompense pour avoir bloqué une série de 3 de l'adversaire        
ENV_REWARD_DEFENSE_2SERIE = 3              #Récompense pour avoir bloqué une série de 2 de l'adversaire

ENV_REWARD_OPPONENT_3SERIE = -50            #Pénalité pour avoir permis à l'adversaire de faire une série de 3



AI_MODELS_PARAMETERS = {
    "v1" : {
        "REPLAYMEMORY_CAPACITY" : 10000,    #Nombre d'expériences conservées par la mémoire
        "REPLAYMEMORY_NBPLAYED" : 200,      #Nombre d'expériences qu'on rejoue
        "GAMMA" : 0.99,                        #Paramètre Gamma de l'équation de Belman
        "LEARNING_RATE" : 0.0001,            #LEARNING RATE
        "TEMPERATURE" : 0.6,                  #Température du modèle.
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

