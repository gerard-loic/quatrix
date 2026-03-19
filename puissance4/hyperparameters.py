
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
GRAPH_LOSSAVG_NB = 200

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
        "LEARNING_RATE" : 0.0005,            #LEARNING RATE (très fine) #0.001
        "LEARNING_RATE_STEP" : 8000,           #Evolution de la learning rate tous les N epochs.
        "LEARNING_RATE_GAMMA" : 0.95,            #Paramètre gamma de l'évolution de la learning rate
        "TEMPERATURE" : 0.6,                  #Température du modèle.
        "MEMORY_REWARDS_CAPACITY" : 1000,    #Nombre de scores qu'on garde en mémoire
        "NAME" : "v1-strong-direct",                       #Nom du modèle
        "EPSILON_START" : 1,
        "EPSILON_END" : 0.01,
        "EPSILON_DECAY" : 0.9999, #0.99985,   
        "EPSILON_ENABLED" : True,
        "TARGET_NETWORK_USE" : True,
        "TARGET_NETWORK_FREQ" : 1500
    },
    "v1-strong-direct-v2" : {
        "REPLAYMEMORY_CAPACITY" : 20000,    #Nombre d'expériences conservées par la mémoire - mémoire max
        "REPLAYMEMORY_NBPLAYED" : 256,      #Nombre d'expériences qu'on rejoue - batch standard
        "GAMMA" : 0.95,                        #Paramètre Gamma de l'équation de Belman - Vision long terme optimale
        "LEARNING_RATE" : 0.0005,            #LEARNING RATE (très fine) #0.001
        "LEARNING_RATE_STEP" : 8000,           #Evolution de la learning rate tous les N epochs.
        "LEARNING_RATE_GAMMA" : 0.95,            #Paramètre gamma de l'évolution de la learning rate
        "TEMPERATURE" : 0.6,                  #Température du modèle.
        "MEMORY_REWARDS_CAPACITY" : 1000,    #Nombre de scores qu'on garde en mémoire
        "NAME" : "v1-strong-direct",                       #Nom du modèle
        "EPSILON_START" : 1,
        "EPSILON_END" : 0.01,
        "EPSILON_DECAY" : 0.49995, #0.99985,   
        "EPSILON_ENABLED" : True,
        "TARGET_NETWORK_USE" : True,
        "TARGET_NETWORK_FREQ" : 1500
    },
    "v1-strong-fixed" : {
        "REPLAYMEMORY_CAPACITY": 50000,      # ✅ 15k → 50k (plus de diversité)
        "REPLAYMEMORY_NBPLAYED": 128,        # ✅ 256 → 128 (updates plus fréquents, moins d'overfitting)
        "GAMMA": 0.95,                       # OK
        "LEARNING_RATE": 0.0007,             # ✅ 0.001 → 0.0005 (plus stable)
        "LEARNING_RATE_STEP": 15000,         # ✅ 8000 → 15000 (décroissance plus lente)
        "LEARNING_RATE_GAMMA": 0.97,         # ✅ 0.95 → 0.97 (décroissance plus douce)
        "TEMPERATURE": 0.6,
        "MEMORY_REWARDS_CAPACITY": 1000,
        "NAME": "v1-strong-fixed",
        
        "EPSILON_START": 1.0,
        "EPSILON_END": 0.05,                 # ✅ 0.01 → 0.05 (exploration minimale)
        "EPSILON_DECAY": 0.9999,             # ✅ 0.99985 → 0.9999 (2x plus lent)
        "EPSILON_ENABLED" : True,

        "TARGET_NETWORK_USE": True,
        "TARGET_NETWORK_FREQ": 2500          # ✅ 1500 → 2500 (plus stable)
    },
    "v1-strong-direct-v2" : {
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
        "EPSILON_DECAY" : 0.99999,   
        "EPSILON_ENABLED" : True,
        "TARGET_NETWORK_USE" : True,
        "TARGET_NETWORK_FREQ" : 1500
    },

    # ========== NIVEAU 1 : Très Facile (Adversaire quasi aléatoire) ==========
    "v1-lvl1": {
        "REPLAYMEMORY_CAPACITY": 15000,     # Capacité modérée pour débuter
        "REPLAYMEMORY_NBPLAYED": 128,       # Batch size petit pour variété
        "GAMMA": 0.95,                      # Discount factor standard
        "LEARNING_RATE": 0.001,             # LR élevé pour apprentissage rapide
        "LEARNING_RATE_STEP": 8000,         # Décroissance tardive
        "LEARNING_RATE_GAMMA": 0.95,        # Décroissance modérée
        "TEMPERATURE": 0.6,                 # Température élevée pour exploration
        "MEMORY_REWARDS_CAPACITY": 1000,    # Historique des récompenses
        "NAME": "v1-lvl1",
        "EPSILON_START": 1.0,               # Exploration maximale au début
        "EPSILON_END": 0.5,                 # Garde de l'exploration résiduelle
        "EPSILON_DECAY": 0.9997,            # Décroissance lente (~10k parties)
        "EPSILON_ENABLED": True,
        "TARGET_NETWORK_USE": True,
        "TARGET_NETWORK_FREQ": 1500,        # Mise à jour fréquente
        "OPPONENT_LEVEL": 1
    },
    "v1-lvl1-eval": {
        "REPLAYMEMORY_CAPACITY": 15000,     # Capacité modérée pour débuter
        "REPLAYMEMORY_NBPLAYED": 128,       # Batch size petit pour variété
        "GAMMA": 0,                      # Discount factor standard
        "LEARNING_RATE": 0,             # LR élevé pour apprentissage rapide
        "LEARNING_RATE_STEP": 8000,         # Décroissance tardive
        "LEARNING_RATE_GAMMA": 0.95,        # Décroissance modérée
        "TEMPERATURE": 0,                 # Température élevée pour exploration
        "MEMORY_REWARDS_CAPACITY": 1000,    # Historique des récompenses
        "NAME": "v1-lvl1-valid",
        "EPSILON_START": 0,               # Exploration maximale au début
        "EPSILON_END": 0,                 # Garde de l'exploration résiduelle
        "EPSILON_DECAY": 0,            # Décroissance lente (~10k parties)
        "EPSILON_ENABLED": True,
        "TARGET_NETWORK_USE": False,
        "TARGET_NETWORK_FREQ": 1500,        # Mise à jour fréquente
        "OPPONENT_LEVEL": 1
    },
    # ========== NIVEAU 2 : Très Facile (Commence à gagner si possible) ==========
    "v1-lvl2": {
        "REPLAYMEMORY_CAPACITY": 18000,     # Légère augmentation
        "REPLAYMEMORY_NBPLAYED": 160,       # Batch légèrement plus grand
        "GAMMA": 0.96,                      # Légère augmentation
        "LEARNING_RATE": 0.001,
        "LEARNING_RATE_STEP": 8000,
        "LEARNING_RATE_GAMMA": 0.95,
        "TEMPERATURE": 0.55,                # Légère diminution
        "MEMORY_REWARDS_CAPACITY": 1000,
        "NAME": "v1-lvl2",
        "EPSILON_START": 0.95,              # Commence plus bas
        "EPSILON_END": 0.45,
        "EPSILON_DECAY": 0.9998,            # Décroissance plus lente
        "EPSILON_ENABLED": True,
        "TARGET_NETWORK_USE": True,
        "TARGET_NETWORK_FREQ": 1600,
        "OPPONENT_LEVEL": 2
    },
     "v1-lvl2-eval": {
        "REPLAYMEMORY_CAPACITY": 18000,     # Légère augmentation
        "REPLAYMEMORY_NBPLAYED": 160,       # Batch légèrement plus grand
        "GAMMA": 0,                      # Légère augmentation
        "LEARNING_RATE": 0,
        "LEARNING_RATE_STEP": 8000,
        "LEARNING_RATE_GAMMA": 0,
        "TEMPERATURE": 0,                # Légère diminution
        "MEMORY_REWARDS_CAPACITY": 1000,
        "NAME": "v1-lvl2-valid",
        "EPSILON_START": 0,              # Commence plus bas
        "EPSILON_END": 0,
        "EPSILON_DECAY": 0,            # Décroissance plus lente
        "EPSILON_ENABLED": True,
        "TARGET_NETWORK_USE": False,
        "TARGET_NETWORK_FREQ": 1600,
        "OPPONENT_LEVEL": 2
    },

     # ========== NIVEAU 3 : Facile (30% stratégique) ==========
    "v1-lvl3": {
        "REPLAYMEMORY_CAPACITY": 20000,
        "REPLAYMEMORY_NBPLAYED": 192,
        "GAMMA": 0.96,
        "LEARNING_RATE": 0.001,           
        "LEARNING_RATE_STEP": 9000,
        "LEARNING_RATE_GAMMA": 0.95,
        "TEMPERATURE": 0.5,
        "MEMORY_REWARDS_CAPACITY": 1200,
        "NAME": "v1-lvl3",
        "EPSILON_START": 0.9,
        "EPSILON_END": 0.4,
        "EPSILON_DECAY": 0.99985,
        "EPSILON_ENABLED": True,
        "TARGET_NETWORK_USE": True,
        "TARGET_NETWORK_FREQ": 1700,
        "OPPONENT_LEVEL": 3
    },

    "v1-lvl3-eval": {
        "REPLAYMEMORY_CAPACITY": 20000,
        "REPLAYMEMORY_NBPLAYED": 192,
        "GAMMA": 0,
        "LEARNING_RATE": 0,           
        "LEARNING_RATE_STEP": 9000,
        "LEARNING_RATE_GAMMA": 0,
        "TEMPERATURE": 0,
        "MEMORY_REWARDS_CAPACITY": 1200,
        "NAME": "v1-lvl3-valid",
        "EPSILON_START": 0,
        "EPSILON_END": 0,
        "EPSILON_DECAY": 0,
        "EPSILON_ENABLED": True,
        "TARGET_NETWORK_USE": False,
        "TARGET_NETWORK_FREQ": 1700,
        "OPPONENT_LEVEL": 3
    },
    # ========== NIVEAU 4 : Facile (40% stratégique + bloque) ==========
    "v1-lvl4": {
        "REPLAYMEMORY_CAPACITY": 25000,
        "REPLAYMEMORY_NBPLAYED": 192,       # ✅ Comme niveau 3
        "GAMMA": 0.97,                       # Légère augmentation
        
        # Learning Rate - Tiers 2
        "LEARNING_RATE": 0.001,              # ✅ Même base que niveaux 1-3
        "LEARNING_RATE_STEP": 12000,         # ✅ Après toutes les parties
        "LEARNING_RATE_GAMMA": 0.95,
        
        "TEMPERATURE": 0.45,
        "MEMORY_REWARDS_CAPACITY": 1200,
        "NAME": "v1-lvl4",
        
        # Epsilon - Continue depuis niveau 3
        "EPSILON_START": 0.40,               # ✅ Valeur attendue après niveau 3
        "EPSILON_END": 0.15,                 # ✅ Descend plus bas
        "EPSILON_DECAY": 0.99987,            # ✅ Progression stable
        "EPSILON_ENABLED": True,
        
        "TARGET_NETWORK_USE": True,
        "TARGET_NETWORK_FREQ": 1800,
        "OPPONENT_LEVEL": 4
    },

    "v1-lvl4-sparse": {
        # Mémoire et batch
        "REPLAYMEMORY_CAPACITY": 30000,      # +20% : SPARSE = signal rare, plus de mémoire aide
        "REPLAYMEMORY_NBPLAYED": 192,        # Inchangé
        "GAMMA": 0.97,                        # Vision à moyen terme
        
        # Learning Rate : légèrement augmenté car SPARSE = signal clair
        "LEARNING_RATE": 0.0012,             # +20% par rapport à 0.001
        "LEARNING_RATE_STEP": 12000,
        "LEARNING_RATE_GAMMA": 0.95,
        
        "TEMPERATURE": 0.45,                 # N/A avec EPSILON_ENABLED
        "MEMORY_REWARDS_CAPACITY": 1200,
        "NAME": "v1-lvl4",
        
        # Epsilon : CRITIQUE pour SPARSE
        # Plus d'exploration nécessaire car signal beaucoup plus rare
        "EPSILON_START": 0.65,               # +62% : compense signal réduit de SPARSE
        "EPSILON_END": 0.10,                 # Légèrement plus bas pour exploitation finale
        "EPSILON_DECAY": 0.99990,            # +30% plus lent : maintient exploration
        "EPSILON_ENABLED": True,
        
        # Target network : légèrement plus espacé pour stabilité
        "TARGET_NETWORK_USE": True,
        "TARGET_NETWORK_FREQ": 2000,         # +11%
        
        "OPPONENT_LEVEL": 4
    },

    "v1-lvl4-eval": {
        "REPLAYMEMORY_CAPACITY": 20000,
        "REPLAYMEMORY_NBPLAYED": 192,
        "GAMMA": 0,
        "LEARNING_RATE": 0,           
        "LEARNING_RATE_STEP": 9000,
        "LEARNING_RATE_GAMMA": 0,
        "TEMPERATURE": 0,
        "MEMORY_REWARDS_CAPACITY": 1200,
        "NAME": "v1-lvl4_best",
        "EPSILON_START": 0,
        "EPSILON_END": 0,
        "EPSILON_DECAY": 0,
        "EPSILON_ENABLED": True,
        "TARGET_NETWORK_USE": False,
        "TARGET_NETWORK_FREQ": 1700,
        "OPPONENT_LEVEL": 3
    },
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

