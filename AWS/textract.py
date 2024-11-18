import os

s3_region_name = os.getenv('AMAZON_REGION')


def request_2_textract(name, bucket_name, aws_session):

    client_textract = aws_session.client("textract", region_name=s3_region_name)

    response = client_textract.analyze_document(
        Document={
            'S3Object': {
                'Bucket': bucket_name,
                'Name': name,
            },
        },
        FeatureTypes=[
            'TABLES',
        ]
    )
    return response
