import json
import os

from boto3 import Session


class LambdaClient:
    def __init__(self, aws_session: Session, logger):
        # Initialise le client S3 avec le nom du bucket et les creds
        self.lambda_client = aws_session.client("lambda", region_name=os.getenv('AMAZON_REGION'))
        self.logger = logger

    def invoke_lambda_fire_forget(self, lambda_function_name, event_payload):
        self.lambda_client.invoke(
            FunctionName=lambda_function_name,
            InvocationType='Event',  # Mode asynchrone
            Payload=json.dumps(event_payload)
        )

        self.logger.info(f"Invocation asynchrone de {lambda_function_name}.")
