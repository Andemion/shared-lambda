import logging
import sys


def get_logger(name=__name__):
    """
    Retourne un Logger configuré pour être utilisé dans les modules.
    Le paramètre `name` permet d'afficher le nom du module appelant dans les logs.
    """

    # Supprime la log automatique d'AWS pour éviter la double log
    # Ne change pas ce qui est envoyé sur stderr et stdout, donc les erreurs arrivent quand même dans CloudWatch
    logging.getLogger().handlers.clear()

    logger = logging.getLogger(name)

    # Supprime tous les handlers existants
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)

    handler = logging.StreamHandler(stream=sys.stdout)  # StreamHandler pour CloudWatch
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    return logger
