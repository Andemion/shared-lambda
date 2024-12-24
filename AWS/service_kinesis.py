import json
import os

from boto3 import Session

s3_region_name = os.getenv('AMAZON_REGION')


class KinesisClient:
    def __init__(self, aws_session: Session, logger):
        # Initialise le client S3 avec le nom du bucket et les creds
        self.kinesis_client = aws_session.client("kinesis", region_name=s3_region_name)
        self.kinesis_stream_name = os.getenv('OCR_KINESIS_STREAM_NAME')
        self.logger = logger

    def publish_kinesis_event(self, file_s3_key, event_payload):
        self.logger.info(f"Publishing on Kinesis stream : {json.dumps(event_payload)}")
        self.kinesis_client.put_record(
            StreamName=self.kinesis_stream_name,
            Data=json.dumps(event_payload),
            # On groupe les events à propos du même fichier sur la même shard du flux Kinesis
            PartitionKey=file_s3_key
        )
