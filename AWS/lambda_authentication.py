# Use this code snippet in your app.
# If you need more information about configurations or implementing the sample code, visit the AWS docs:
# https://aws.amazon.com/developers/getting-started/python/
import json
import os

import boto3
from botocore.exceptions import ClientError


def check_aws_secret(request_secret):

    secret_name = os.getenv('AWS_SECRETMANAGER_NAME')
    secret_key = os.getenv('AWS_SECRETMANAGER_KEY')
    aws_region = os.getenv('AMAZON_REGION')

    # Create a Session to authenticate calls
    if os.getenv("LOCAL_ENVIRONMENT"):
        # We use an Api-Key when code in run in development environment
        session = boto3.session.Session(
            aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
            aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY'),
            region_name=aws_region
        )
    else:
        # Otherwise, it is the lambda execution role that will carry permissions
        session = boto3.session.Session()

    client = session.client(service_name='secretsmanager', region_name=aws_region)

    # In this sample we only handle the specific exceptions for the 'GetSecretValue' API.
    # See https://docs.aws.amazon.com/secretsmanager/latest/apireference/API_GetSecretValue.html
    # We rethrow the exception by default

    try:
        get_secret_value_response = client.get_secret_value(
            SecretId=secret_name
        )

        if 'SecretString' in get_secret_value_response:
            secret_response = json.loads(get_secret_value_response['SecretString't ])

            if secret_key in secret_response:
                if secret_response[secret_key] == request_secret:
                    return session
        return None

    except ClientError as e:
        if e.response['Error']['Code'] == 'DecryptionFailureException':
            # Secrets Manager can't decrypt the protected secret text using the provided KMS key.
            # Deal with the exception here, and/or rethrow at your discretion.
            raise e
        elif e.response['Error']['Code'] == 'InternalServiceErrorException':
            # An error occurred on the server side.
            # Deal with the exception here, and/or rethrow at your discretion.
            raise e
        elif e.response['Error']['Code'] == 'InvalidParameterException':
            # You provided an invalid value for a parameter.
            # Deal with the exception here, and/or rethrow at your discretion.
            raise e
        elif e.response['Error']['Code'] == 'InvalidRequestException':
            # You provided a parameter value that is not valid for the current state of the resource.
            # Deal with the exception here, and/or rethrow at your discretion.
            raise e
        elif e.response['Error']['Code'] == 'ResourceNotFoundException':
            # We can't find the resource that you asked for.
            # Deal with the exception here, and/or rethrow at your discretion.
            raise e
