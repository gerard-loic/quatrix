from datetime import datetime
import puissance4.hyperparameters as hp


class Log:
    @staticmethod
    def init():
        Log.cli = False
        Log.file = False
        Log.fileName = hp.FOLDER_LOGS+datetime.today().strftime(hp.STATS_FILENAME_FORMAT)
        Log.levels = ["NOTICE", "WARNING", "ERROR"]
    
    @staticmethod
    def enableCli():
        Log.cli = True

    @staticmethod
    def disableCli():
        Log.cli = False

    @staticmethod
    def enableFile():
        Log.file = True
        Log.cursor = open(Log.fileName, "w")

    @staticmethod
    def disableFile():
        Log.file = False

    @staticmethod
    def setLevels(levels:list):
        Log.levels = levels

    @staticmethod
    def w(content, level:str="NOTICE"):
        if Log.cli and level in Log.levels:
            print(content)
        if Log.file and level in Log.levels:
            Log.cursor.write(str(content)+"\n")
    
    
   