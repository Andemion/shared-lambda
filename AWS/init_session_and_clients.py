import os
import boto3

from shared.AWS.service_opensearch import OpensearchClient
from shared.AWS.service_kinesis import KinesisClient
from shared.AWS.s3 import S3Client
from shared.AWS.service_lambda import LambdaClient
from shared.AWS.textract import TextractClient
from shared.AWS.lambda_authentication import SECRETMANAGER


def get_session(logger):
    # Create a Session to authenticate calls
    if os.getenv("LOCAL_ENVIRONMENT"):
        # We use an Api-Key when code in run in development environment
        logger.info("Using local environment")
        return boto3.session.Session(
            aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
            aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY'),
            region_name=os.getenv('AMAZON_REGION')
        )
    else:
        logger.info("Using default environment")
        # Otherwise, it is the lambda execution role that will carry permissions
        return boto3.session.Session()


def get_secret_manager_client(session, logger):
    return SECRETMANAGER(session, logger)


def get_kinesis_client(session, logger):
    return KinesisClient(session, logger)


def get_textract_client(session, logger):
    return TextractClient(session, logger)


def get_s3_client(session, logger):
    return S3Client(session, logger)


def get_lambda_client(session, logger):
    return LambdaClient(session, logger)


def get_open_search_client(es_index, logger):
    return OpensearchClient(es_index, logger)
