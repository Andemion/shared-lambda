import json
import os

import boto3


class KinesisClient:
    def __init__(self):
        # Initialise le client S3 avec le nom du bucket et les creds
        self.kinesis_client = boto3.client("kinesis",
                                           region_name=os.getenv('AWS_REGION'))
        self.kinesis_stream_name = os.getenv('OCR_KINESIS_STREAM_NAME')

    def publish_kinesis_event(self, file_s3_key, event_payload):
        self.kinesis_client.put_record(
            StreamName=self.kinesis_stream_name,
            Data=json.dumps(event_payload),
            # On groupe les events à propos du même fichier sur la même shard du flux Kinesis
            PartitionKey=file_s3_key
        )
