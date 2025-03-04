import logging
import os
from typing import Dict, Any
from botocore.exceptions import ClientError
from boto3 import Session

class DynamoDB:
    def __init__(self, aws_session: Session, logger: logging.Logger):
        """
        Initialise le client DynamoDB.
        :param aws_session: La session AWS qui porte l'authentification.
        :param table_name: Nom de la table DynamoDB.
        :param id_name: Nom de la colonne id de la table.'
        :param logger: Logger pour consigner les événements.
        """
        region = os.getenv('AMAZON_REGION')

        if not region :
            raise ValueError("La variable d'environnement 'AMAZON_REGION' doit être définie.")

        self.dynamo_client = aws_session.client("dynamodb", region_name=region)
        self.table_name = ""
        self.id_name = ""
        self.logger = logger

    def set_table_and_id_name(self, table_need, id_name):
        tables = self.dynamo_client.list_tables()
        if table_need not in tables['TableNames']:
            self.logger.info(f"La table {table_need} n'existe pas. Creation de la table.")
            self.dynamo_client.create_table(
                table_name=table_need,
                attribute_definitions=[
                    {
                        id_name: 'id',

                    }
                ],
                key_schema=[
                    {
                        id_name: 'id',
                    }
                ]
            )
        self.table_name = table_need
        self.id_name = id_name
        return True

    def get_item_from_dynamo(self, object_id: str):
        if self.table_name == "" and self.id_name == "":
            self.logger.error(f"nom de table et/ou nom d'id non initialisé")
            return None

        self.logger.info(f"Verification de l'existence d'un item dans la table DynamoDB : {id}")
        try:
            response = self.dynamo_client.get_item(
                TableName=self.table_name,
                Key={
                    self.id_name: {
                        'id': object_id
                    }
                }
            )
        except ClientError as e:
            self.logger.error(f"Erreur lors de la recupération de l'item {object_id} dans la table {self.table_name} DynamoDB : {e}")
            return {"error": True, "message": e}

        return response.get("Item", None)

    def update_item_to_dynamo(self, object_id:str, item: Dict[str, Any]):
        if self.table_name == "" and self.id_name == "":
            self.logger.error(f"nom de table et/ou nom d'id non initialisé")
            return None

        self.logger.info(f"Update d'un item dans la table DynamoDB : {item}")
        try:
            self.dynamo_client.update_item(
                TableName=self.table_name,
                Key={
                    self.id_name: {
                        'id': object_id
                    }
                },
                Item=item
            )
        except ClientError as e:
            self.logger.error(f"Erreur lors de l'update de l'item {object_id} dans la table {self.table_name} DynamoDB : {e}")
            return {"error": True, "message": e}
        return item

    def put_item_to_dynamo(self, object_id:str, item: Dict[str, Any]):
        if self.table_name == "" and self.id_name == "":
            self.logger.error(f"nom de table et/ou nom d'id non initialisé")
            return None

        self.logger.info(f"Enregistrement d'un item dans la table DynamoDB : {item}")
        try:
            self.dynamo_client.put_item(
                TableName=self.table_name,
                Key={
                    self.id_name: {
                        'id': object_id
                    }
                },
                Item=item
            )
        except ClientError as e:
            self.logger.error(f"Erreur lors de l'enregistrement de l'item {item} dans la table {self.table_name} DynamoDB : {e}")
            return {"error": True, "message": e}
        return item