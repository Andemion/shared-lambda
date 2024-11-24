import os
import boto3
from botocore.exceptions import ClientError
from shared.AWS.service_opensearch import OpensearchClient
from shared.AWS.service_kinesis import KinesisClient
from shared.AWS.s3 import S3Client
from shared.AWS.service_lambda import LambdaClient
from shared.AWS.textract import TextractClient


def get_session():
    # Create a Session to authenticate calls
    if os.getenv("LOCAL_ENVIRONMENT"):
        # We use an Api-Key when code in run in development environment
        return boto3.session.Session(
            aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
            aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY'),
            region_name=os.getenv('AMAZON_REGION')
        )
    else:
        # Otherwise, it is the lambda execution role that will carry permissions
        return boto3.session.Session()


def get_secret_manager_client(session):
    return session.client(service_name='secretsmanager', region_name=os.getenv('AMAZON_REGION'))


def get_kinesis_client(session):
    return KinesisClient(session)


def get_open_search_client(session, es_index):
    return OpensearchClient(es_index)


def gt_textract_client(session):
    return TextractClient(session)


def get_s3_client(session):
    return S3Client(session)


def get_lambda_client(session):
    return LambdaClient(session)
