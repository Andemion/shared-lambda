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

        if not region :
            raise ValueError("La variable d'environnement 'AMAZON_REGION' doit être définie.")

        self.sqs_client = aws_session.client("sqs", region_name=region)
        self.logger = logger

    def receive_message(self, queue_url: str) -> Optional[Dict[str, Any]]:
        """
        Récupère un message de la file SQS.

        :return: Le message SQS ou None si aucun message n'est disponible.
        """
        self.logger.info("Tentative de lecture d'un message dans la file SQS.")
        try:
            response = self.sqs_client.receive_message(
                QueueUrl=queue_url,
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

    def send_message(self, queue_url: str, message_body: Dict[str, Any]) -> bool:
        """
            Envoie un message à la file SQS.

            :param message_body: Le contenu du message à envoyer (dictionnaire Python).
            :return: True si le message a été envoyé avec succès, False sinon.
            """
        self.logger.info(f"Tentative d'envoi d'un message à la file SQS : {message_body}")
        # Vérifier si message_body est déjà une chaîne JSON ou non
        if isinstance(message_body, str):
            serialized_body = message_body  # Ne pas sérialiser si c'est déjà une chaîne JSON
        else:
            serialized_body = json.dumps(message_body)  # Sérialiser si c'est un dict
        try:
            response = self.sqs_client.send_message(
                QueueUrl=queue_url,
                MessageBody=serialized_body  # Le corps du message doit être une chaîne JSON
            )
            self.logger.info(f"Message envoyé avec succès. ID du message : {response.get('MessageId')}")
            return True
        except ClientError as e:
            self.logger.error(f"Erreur lors de l'envoi du message SQS : {e}")
            return False

    def delete_message(self, queue_url: str, message: Dict[str, Any]) -> bool:
        """
        Supprime un message de la file SQS.

        :param message: Le message à supprimer.
        :return: True si la suppression a réussi, False sinon.
        """
        try:
            self.sqs_client.delete_message(
                QueueUrl=queue_url,
                ReceiptHandle=message['ReceiptHandle']
            )
            self.logger.info("Message supprimé avec succès de la file.")
            return True
        except ClientError as e:
            self.logger.error(f"Erreur lors de la suppression du message SQS : {e}")
            return False
