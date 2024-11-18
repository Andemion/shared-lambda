import logging
import os

from botocore.exceptions import ClientError

s3_region_name = os.getenv('AMAZON_REGION')


def create_presigned_url(bucket_name, object_name, aws_session, expiration=3600):

    client_s3 = aws_session.client("s3", region_name=s3_region_name)

    try:
        response = client_s3.generate_presigned_url('get_object',
                                                    Params={'Bucket': bucket_name,
                                                            'Key': object_name},
                                                    ExpiresIn=expiration)
    except ClientError as e:
        logging.error(e)
        return None

    return response


def download_pdf_from_s3(file_name, bucket_name, file_path, aws_session):
    client_s3 = aws_session.client("s3", region_name=s3_region_name)

    with open(file_path, 'wb') as f:
        client_s3.download_fileobj(bucket_name, file_name, f)
        f.close()

    return file_path

