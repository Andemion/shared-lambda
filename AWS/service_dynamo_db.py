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
                    'job_id': f"JOB#{job_id}",
                    'sk': f"JOB#{job_id}",
                    'type': 'job',
                    'job_task': job_task,
                    'req_count': 0,
                    'completed_count': 0,
                    'req_generating_other_requests_count': 0,  # Nouvelle colonne pour compteur de requêtes génératrices
                    'req_generating_other_requests_completed': 0,
                    # Nouvelle colonne pour compteur des génératrices terminées
                    'status': 'pending'
                }
            )
            self.logger.info(f"Job ajouté avec succès : {job_id}")
        except Exception as e:
            self.logger.info(f"Erreur lors de l'ajout du job : {str(e)}")


    def add_request(self, job_id, url, is_generating=False):
        """
        Ajouter une nouvelle requête (request) associée à un job
        :param job_id: Identifiant du job
        :param url: URL unique (utilisée comme Sort Key de la requête)
        :param is_generating: indique sur la requête est de type génératrice de nouvelles requêtes
        """
        try:
            self.table.put_item(
                Item={
                    'job_id': f"JOB#{job_id}",
                    'sk': f"REQUEST#{url}",
                    'type': 'request',
                    'status_code': None,
                    'retry_count': 0,
                    'req_generating_other_request': is_generating,  # Identifie si request est génératrice
                    'generation_completed': False  # Statut de la génération
                },
                ConditionExpression="attribute_not_exists(job_id) AND attribute_not_exists(sk)"
            )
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
            self.logger.info(f"Requête ajoutée pour Job : {job_id}, URL : {url}.")
            if is_generating:
                # Mise à jour du nombre de requêtes génératrices dans le job
                self.table.update_item(
                    Key={
                        'job_id': f"JOB#{job_id}",
                        'sk': f"JOB#{job_id}"
                    },
                    UpdateExpression="""
                           SET req_generating_other_requests_count = req_generating_other_requests_count + :gen_increment
                       """,
                    ExpressionAttributeValues={
                        ':gen_increment': 1
                    }
                )
                self.logger.info(f"Statistiques mises à jour pour le job {job_id}")
        except Exception as e:
            self.logger.info(f"Erreur lors de l'ajout de la requête : {str(e)}")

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
            self.logger.info(f"Erreur : {str(e)}")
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
            self.logger.info(f"Trouvez {len(items)} éléments associés au Job {job_id}.")
            return items
        except Exception as e:
            self.logger.info(f"Erreur lors de la récupération des requêtes : {e}")
            return None

    def update_request_status(self, job_id, url, status_code, is_generation_completed=False, retry_increment=1):
        """
        Mettre à jour le statut et incrémenter les tentatives d'une requête.
        :param job_id: identifiant du job
        :param url: URL correspondant à la requête
        :param status_code: nouveau code de statut
        :param is_generation_completed: True si la requête était génératrice de nouvelles requêtes et que la génération est terminée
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
            self.logger.info(f"Requête {url} mise à jour pour Job {job_id}.")

            self.logger.info(f"Requête mise à jour : {response['Attributes']}")
        except Exception as e:
            self.logger.info(f"Erreur lors de la mise à jour de la requête : {e}")

    def update_request_generation_status(self, job_id, url, is_generation_completed=False):
        """
        Mettre à jour le statut et incrémenter les tentatives d'une requête.
        :param job_id: identifiant du job
        :param url: URL correspondant à la requête
        :param status_code: nouveau code de statut
        :param is_generation_completed: True si la requête était génératrice de nouvelles requêtes et que la génération est terminée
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
                    SET generation_completed = :generation_completed
                """,
                ExpressionAttributeValues={
                    ':generation_completed': is_generation_completed
                },
                ReturnValues='UPDATED_NEW'
            )
            # Si la requête était génératrice et qu'elle a fini de générer alors on met à jour les compteur du job
            if is_generation_completed:
                self.table.update_item(
                    Key={
                        'job_id': f"JOB#{job_id}",
                        'sk': f"JOB#{job_id}"
                    },
                    UpdateExpression="""
                           SET req_generating_other_requests_completed = req_generating_other_requests_completed + :comp_increment
                       """,
                    ExpressionAttributeValues={
                        ':comp_increment': 1
                    }
                )
                self.logger.info(f"Statistiques mises à jour pour le job {job_id}")
            self.logger.info(f"Requête {url} mise à jour pour Job {job_id}.")

            self.logger.info(f"Requête mise à jour : {response['Attributes']}")
        except Exception as e:
            self.logger.info(f"Erreur lors de la mise à jour de la requête : {e}")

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
                self.logger.info(f"Statut du Job {job_id} : {item['status']}")
                self.logger.info(f"Requêtes génératrices en cours : {item.get('req_generating_other_requests_count', 0)}")
                self.logger.info(f"Requêtes génératrices terminées : {item.get('req_generating_other_requests_completed', 0)}")
                return item
            else:
                self.logger.info(f"Aucun job trouvé pour {job_id}")
        except Exception as e:
            self.logger.info(f"Erreur lors de la récupération du statut du job : {e}")


    def fetch_finished_jobs(self):
        """
        Récupère tous les jobs avec type='job' et status='finished' depuis DynamoDB.
        """

        try:
            # Requêtes utilisant les conditions
            response = self.table.scan(
                FilterExpression=Key('type').eq('job') & Key('status').eq('finished')
            )
            return response.get("Items", [])
        except ClientError as e:
            self.logger.error(f"Erreur lors de la récupération des jobs : {e.response['Error']['Message']}")
            return []
        except Exception as e:
            self.logger.error(f"Erreur inconnue lors de la récupération des jobs : {e}")
            return []
