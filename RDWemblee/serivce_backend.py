import base64
import logging
import os
import requests


class BackendClient:
    def __init__(self, logger: logging.Logger):
        self.logger = logger
        self.username = os.getenv("RD_WEMBLEE_USERNAME")
        self.password = os.getenv("RD_WEMBLEE_PASSWORD")
        self.login_url = f'{os.getenv("RD_WEMBLEE_URL")}/v1/auth/token'
        self.update_chunking_url = f'{os.getenv("RD_WEMBLEE_URL")}/v1/files/updateChunkingStatus'
        self.update_ocr_url = f'{os.getenv("RD_WEMBLEE_URL")}/v1/files/updateOCRStatus'
        self.update_extract_acte_url = f'{os.getenv("RD_WEMBLEE_URL")}/v1/objectmetiers/massupdate/fields'

        ##########
        # Authentification pour obtenir le token
        credentials = f"{self.username}:{self.password}"
        encoded_credentials = base64.b64encode(credentials.encode('ascii')).decode('ascii')
        headers = {
            'Authorization': f'Basic {encoded_credentials}',
            'Content-Type': 'application/json'
        }

        auth_response = requests.post(self.login_url, headers=headers)
        auth_response.raise_for_status()  # Vérifie si la requête a échoué

        token = auth_response.json().get('token')
        if not token:
            raise Exception("Impossible de récupérer le token d'authentification.")

        self.token = token

    def get_backend_token(self):
        return self.token


    def send_message_2_rd(self, update_payload, url):

        self.logger.info(f"Authentification aurpès du backend réussie.")
        headers = {
            'Authorization': f'Bearer {self.token}',
            'Content-Type': 'application/json'
        }
        requests.post( url, headers=headers, json=update_payload)
        return


    def update_chunking_status(self, update_payload):

        self.send_message_2_rd(update_payload, self.update_chunking_url)
        self.logger.info(f"Message consolidé d'update du statut de chunking envoyé.")
        return


    def update_extract_acte_responses(self, update_payload):

        self.send_message_2_rd(update_payload, self.update_extract_acte_url)
        self.logger.info(f"Message consolidé d'update des fields d'un objet métier envoyé.")
        return


    def update_ocr_status(self, update_payload):

        self.send_message_2_rd(update_payload, self.update_ocr_url)
        self.logger.info("Notification d'avancement envoyée avec succès.")
        return
