import json
import logging
import os

from boto3 import Session

s3_region_name = os.getenv('AMAZON_REGION')


class KinesisClient:
    def __init__(self, aws_session: Session, logger: logging.Logger):
        """
         Initialise le client S3 avec le nom du bucket et les creds

        :param aws_session: la session AWS qui porte l'authentification pour accéder au flux Kinesis
        :param logger: client pour logger
        """
        self.kinesis_client = aws_session.client("kinesis", region_name=s3_region_name)
        self.kinesis_stream_name = os.getenv('OCR_KINESIS_STREAM_NAME')
        self.logger = logger

    def publish_kinesis_event(self, stream_partition_key: str, event_payload: dict) -> None:
        """
        Transpose le payload fournit en JSON, log l'opération et publie le JSON dans le flux kinesis du client.
        La clef de partition sert à grouper les shards de kinesis côté AWS, elle doit avoir un intérêt computationnel.

        :param stream_partition_key: destination directory (WARNING : no directory existence check)
        :param event_payload: liste des messages d'invocations de lambda'
        """
        parsed_payload = json.dumps(event_payload)
        self.logger.info(f"Publishing on Kinesis stream : {parsed_payload}")
        push_response = self.kinesis_client.put_record(
            StreamName=self.kinesis_stream_name,
            Data=parsed_payload,
            PartitionKey=stream_partition_key
        )
        self.logger.info(f"Stream response: {push_response}")
        return push_response
