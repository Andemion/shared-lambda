import logging
import sys


def get_logger(name=__name__):
    """
    Retourne un Logger configuré pour être utilisé dans les modules.
    Le paramètre `name` permet d'afficher le nom du module appelant dans les logs.
    """
    logger = logging.getLogger(name)
    if not logger.hasHandlers():  # Évite d'ajouter plusieurs fois des handlers
        handler = logging.StreamHandler(stream=sys.stdout)  # StreamHandler pour CloudWatch
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
        logger.propagate = True
    return logger
