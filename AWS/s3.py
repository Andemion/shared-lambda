import logging
import os
import io

from boto3 import Session
from botocore.exceptions import ClientError

s3_region_name = os.getenv('AMAZON_REGION')


class S3Client:
    def __init__(self, aws_session: Session):
        self.client = aws_session.client('s3', region_name=s3_region_name)

    def download_file_FS(self, bucket_name, file_key, local_dir):
        self.client("s3",
                    region_name=s3_region_name)

        local_path = os.path.join(local_dir, os.path.basename(file_key))
        self.client.download_file(bucket_name, file_key, local_path)

    def download_file_FS_byte_buffer(self, bucket_name, file_key):
        # Télécharge un fichier depuis S3 et le garde en mémoire sous forme de BytesIO
        file_buffer = io.BytesIO()
        self.client.download_fileobj(bucket_name, file_key, file_buffer)

        # Remettre le curseur du buffer au début pour la lecture côté appelant
        file_buffer.seek(0)

        return file_buffer

    def upload_image_to_s3(self, image_bytes, image_ext, file_name, metadata=None):
        # Upload simple d'image sur le S3
        s3_bucket = os.getenv('S3_IMAGE_OUPUT_BUCKET')

        s3_image_output_filename = ""
        if os.getenv('S3_IMAGE_OUPUT_PREFIX') and len(os.getenv('S3_IMAGE_OUPUT_PREFIX')) > 0:
            s3_image_output_filename = f"{os.getenv('S3_IMAGE_OUPUT_PREFIX')}/"
        s3_image_output_filename = f"{s3_image_output_filename}{file_name}.{image_ext}"

        self.client.put_object(
            Bucket=s3_bucket,
            Key=s3_image_output_filename,
            Body=image_bytes,
            ContentType=f'image/{image_ext}',
            Metadata=metadata or {}  # Ajouter des métadonnées si présentes
        )
        print(f"Image uploadée sur S3: s3://{s3_bucket}/{s3_image_output_filename}")


# TODO: Passer cet appel de fonction dans le client et reporter la modif dans les repos concernés
# TODO: Si un repo est concerné, il faut modifier l'instanciation du client et l'appel à la fonction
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
