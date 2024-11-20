import json
import os

from boto3 import Session


class LambdaClient:
    def __init__(self, aws_session: Session):
        # Initialise le client S3 avec le nom du bucket et les creds
        self.lambda_client = aws_session.client("lambda",
                                          region_name=os.getenv('ORCHESTRATOR_AWS_REGION'))

    def invoke_lambda_fire_forget(self, lambda_function_name, event_payload):
        self.lambda_client.invoke(
            FunctionName=lambda_function_name,
            InvocationType='Event',  # Mode asynchrone
            Payload=json.dumps(event_payload)
        )

        print(f"Invocation asynchrone de {lambda_function_name}.")
