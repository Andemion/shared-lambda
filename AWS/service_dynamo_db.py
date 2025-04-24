import logging
import os
from typing import Dict, Any
from botocore.exceptions import ClientError
from boto3 import Session
from boto3.dynamodb.conditions import Key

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
        jobsTable = os.getenv('JOBS_TABLE')

        if not region :
            raise ValueError("La variable d'environnement 'AMAZON_REGION' doit être définie.")

        self.dynamo_resource = aws_session.resource("dynamodb", region_name=region)
        self.table = None
        self.table_name = ""
        self.id_name = ""
        self.logger = logger
        self.jobsTable = jobsTable

    def set_table_and_id_name(self, table_need, id_name):
        try:
            self.table = self.dynamo_resource.Table(table_need)
            self.table.load()  # Vérifie si la table existe
            self.table_name = table_need
            self.id_name = id_name
            self.logger.debug(f"Table {table_need} trouvée dans DynamoDB.")
            return True
        except Exception as e:
            self.logger.error(f"Erreur : La table {table_need} n'existe pas. {e}")
            return {"error": True, "message": str(e)}


    def get_item_from_dynamo(self, object_id: str):
        if self.table_name == "" or self.id_name == "":
            self.logger.error(f"nom de table et/ou nom d'id non initialisé")
            return {"error": True, "message": "nom de table et nom d'id non initialisé"}

        self.logger.debug(f"Verification de l'existence d'un item dans la table DynamoDB : {object_id}")
        try:
            response = self.table.get_item(Key={self.id_name: object_id})
            return response.get("Item", None)  # Retourne directement l'élément (si trouvé)
        except Exception as e:
            self.logger.error(f"Erreur lors de la récupération de {object_id} : {e}")
            return {"error": True, "message": str(e)}


    def get_all_items_from_dynamo(self, keys = {}):
        try:
            if keys:
                filter_expression = " AND ".join(f"{k} = :{k}" for k in keys.keys())
                expression_values = {f":{k}": v for k, v in keys.items()}

                response = self.table.scan(
                    FilterExpression=filter_expression,
                    ExpressionAttributeValues=expression_values
                )
            else:
                response = self.table.scan()

            items = response.get("Items", [])
            if not items:
                self.logger.error("Aucun élément trouvé.")
                return None

            return items
        except Exception as e:
            self.logger.error(f"Erreur : {e}")
            return {"error": True, "message": str(e)}


    def update_item_to_dynamo(self, object_id: str, updates: Dict[str, Any],update_expression: str = "",expression_values: Dict[str, Any] = {}):
        if self.table_name == "" or self.id_name == "":
            self.logger.error(f"nom de table et/ou nom d'id non initialisé")
            return {"error": True, "message": "nom de table et nom d'id non initialisé"}

        try:
            update_expression = "SET " + ", ".join(f"{k} = :{k}" for k in updates.keys())
            expression_values = {f":{k}": v for k, v in updates.items()}

            self.table.update_item(
                Key={self.id_name: object_id},
                UpdateExpression=update_expression,
                ExpressionAttributeValues=expression_values,
            )
            return True
        except Exception as e:
            self.logger.error(f"Erreur lors de la mise à jour : {e}")
            return {"error": True, "message": str(e)}


    def put_item_to_dynamo(self, item: Dict[str, Any]):
        if self.table_name == "":
            self.logger.error(f"nom de table non initialisé")
            return {"error": True, "message": "Nom de table non initialisé."}

        self.logger.debug("Enregistrement d'un item dans la table DynamoDB")
        try:
            self.table.put_item(Item=item)
            return item
        except Exception as e:
            self.logger.error(f"Erreur lors de l'insertion : {e}")
            return {"error": True, "message": str(e)}


    def delete_item_from_dynamo(self, object_id: str):
        if self.table_name == "" or self.id_name == "":
            self.logger.error(f"nom de table et/ou nom d'id non initialisé")
            return {"error": True, "message": "nom de table et nom d'id non initialisé"}

        self.logger.debug(f"Tentative de suppression de l'item {object_id} dans la table {self.table_name}.")
        try:
            self.table.delete_item(Key={self.id_name: object_id})
            return {"error": False, "message": f"Item {object_id} deleted for table {self.table_name}"}
        except Exception as e:
            self.logger.error(f"Erreur : {e}")
            return {"error": True, "message": str(e)}

    # Gestion des jobs globaux


    def add_job(self, job_id, job_task):
        """
        Ajouter un job dans DynamoDB.
        :param job_id: identifiant unique du job
        :param job_task: Nom de la tâche à effectuer sur le job
        """
        try:
            # Insérer le job avec req_count / completed_count initialisé à 0
            self.table.put_item(
                Item={
                    'job_id': f"JOB#{job_id}",  # Partition Key
                    'sk': f"JOB#{job_id}",  # Sort Key identifiant le job
                    'type': 'job',  # Type: job
                    'job_task' : job_task,
                    'req_count': 0,  # Nombre total de requêtes associées
                    'completed_count': 0,  # Nombre de requêtes complètes
                    'status': 'pending'  # Statut initial du job
                }
            )
            print(f"Job ajouté avec succès : {job_id}")
        except Exception as e:
            print(f"Erreur lors de l'ajout du job : {str(e)}")


    def add_request(self, job_id, url):
        """
        Ajouter une nouvelle requête (request) associée à un job
        :param job_id: Identifiant du job
        :param url: URL unique (utilisée comme Sort Key de la requête)
        """
        try:
            # Insérer une nouvelle requête
            self.table.put_item(
                Item={
                    'job_id': f"JOB#{job_id}",  # Partition Key
                    'sk': f"REQUEST#{url}",  # Sort Key unique pour la requête
                    'type': 'request',  # Type: request
                    'status_code': None,  # Status non déterminé (initialement)
                    'retry_count': 0  # Nombre de tentatives initial
                },
                ConditionExpression="attribute_not_exists(job_id) AND attribute_not_exists(sk)"
                # Empêche d'écraser une ligne existante
            )
            # Met à jour le compteur de requêtes associé au job
            self.table.update_item(
                Key={
                    'job_id': f"JOB#{job_id}",
                    'sk': f"JOB#{job_id}"
                },
                UpdateExpression="SET req_count = req_count + :increment",
                ExpressionAttributeValues={
                    ":increment": 1
                }
            )
            print(f"Requête ajoutée au Job ID {job_id}, URL : {url}.")
        except Exception as e:
            print(f"Erreur lors de l'ajout de la requête : {str(e)}")

    def get_job_and_requests(self, job_id):
        """
        Récupère un job et toutes ses requêtes
        :param job_id: Identifiant du job
        """
        try:
            response = self.table.query(
                KeyConditionExpression=Key('job_id').eq(f"JOB#{job_id}")
            )
            return response['Items']
        except Exception as e:
            print(f"Erreur : {str(e)}")
            return None

    def get_requests_for_job(self, job_id):
        """
        Récupérer toutes les requêtes associées à un job donné.
        :param job_id: identifiant du job
        :return: liste des éléments (job et requêtes)
        """
        try:
            response = self.table.query(
                KeyConditionExpression=Key('job_id').eq(f"JOB#{job_id}")
            )
            items = response['Items']
            print(f"Trouvez {len(items)} éléments associés au Job {job_id}.")
            return items
        except Exception as e:
            print(f"Erreur lors de la récupération des requêtes : {e}")
            return None

    def update_request_status(self, job_id, url, status_code, retry_increment=1):
        """
        Mettre à jour le statut et incrémenter les tentatives d'une requête.
        :param job_id: identifiant du job
        :param url: URL correspondant à la requête
        :param status_code: nouveau code de statut
        :param retry_increment: incrément du compteur de tentatives (par défaut 1)
        """
        try:
            # Mise à jour du statut et du nombre de tentatives
            response = self.table.update_item(
                Key={
                    'job_id': f"JOB#{job_id}",
                    'sk': f"REQUEST#{url}"
                },
                UpdateExpression="""
                    SET status_code = :status_code,
                        retry_count = retry_count + :retry_increment
                """,
                ExpressionAttributeValues={
                    ':status_code': status_code,
                    ':retry_increment': retry_increment
                },
                ReturnValues='UPDATED_NEW'
            )

            # Si status_code est défini, incrémenter completed_count du job
            if status_code:
                self.table.update_item(
                    Key={
                        'job_id': f"JOB#{job_id}",
                        'sk': f"JOB#{job_id}"
                    },
                    UpdateExpression="SET completed_count = completed_count + :increment",
                    ExpressionAttributeValues={
                        ":increment": 1
                    }
                )

            print(f"Requête mise à jour : {response['Attributes']}")
        except Exception as e:
            print(f"Erreur lors de la mise à jour de la requête : {e}")

    def get_job_status(self, job_id):
        """
        Récupérer le statut d'un job.
        :param job_id: identifiant du job
        """
        try:
            response = self.table.get_item(
                Key={
                    'job_id': f"JOB#{job_id}",
                    'sk': f"JOB#{job_id}"
                }
            )
            item = response.get('Item')
            if item:
                print(f"Statut du Job {job_id} : {item['status']}")
                return item
            else:
                print(f"Aucun job trouvé pour {job_id}")
        except Exception as e:
            print(f"Erreur lors de la récupération du statut du job : {e}")
