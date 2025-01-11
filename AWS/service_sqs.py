import json
import logging
import os
from typing import Optional, Dict, Any
from botocore.exceptions import ClientError
from boto3 import Session

class SQSClient:
    def __init__(self, aws_session: Session, logger: logging.Logger):
        """
        Initialise le client SQS.

        :param aws_session: La session AWS qui porte l'authentification pour accéder au flux SQS.
        :param logger: Logger pour consigner les événements.
        """
        region = os.getenv('AMAZON_REGION')
        queue_url = os.getenv('SQS_QUEUE_URL')

        if not region or not queue_url:
            raise ValueError("Les variables d'environnement 'AMAZON_REGION' et 'SQS_QUEUE_URL' doivent être définies.")

        self.sqs_client = aws_session.client("sqs", region_name=region)
        self.queue_url = queue_url
        self.logger = logger

    def receive_message(self) -> Optional[Dict[str, Any]]:
        """
        Récupère un message de la file SQS.

        :return: Le message SQS ou None si aucun message n'est disponible.
        """
        self.logger.info("Tentative de lecture d'un message dans la file SQS.")
        try:
            response = self.sqs_client.receive_message(
                QueueUrl=self.queue_url,
                MaxNumberOfMessages=1,  # Dépile un seul message à la fois
                WaitTimeSeconds=0  # Pas d'attente
            )
            messages = response.get("Messages", [])
            if not messages:
                self.logger.info("Aucun message disponible dans la file.")
                return None
            self.logger.info(f"Message reçu avec succès : {messages[0]}")
            return messages[0]
        except ClientError as e:
            self.logger.error(f"Erreur lors de la lecture de la file SQS : {e}")
            return None

    def delete_message(self, message: Dict[str, Any]) -> bool:
        """
        Supprime un message de la file SQS.

        :param message: Le message à supprimer.
        :return: True si la suppression a réussi, False sinon.
        """
        try:
            self.sqs_client.delete_message(
                QueueUrl=self.queue_url,
                ReceiptHandle=message['ReceiptHandle']
            )
            self.logger.info("Message supprimé avec succès de la file.")
            return True
        except ClientError as e:
            self.logger.error(f"Erreur lors de la suppression du message SQS : {e}")
            return False
