import os
import json
import requests


class OpenSearchException(Exception):
    """Base exception for OpenSearch-related errors."""
    pass


class OpenSearchConnectionError(OpenSearchException):
    """Exception for connection-related issues."""
    pass


class OpenSearchAuthenticationError(OpenSearchException):
    """Exception for authentication-related issues."""
    pass


class OpenSearchRequestError(OpenSearchException):
    """Exception for request/response-related errors."""
    pass


class OpensearchClient:
    DOC_ENDPOINT = "/_doc"
    SEARCH_ENDPOINT = "/_search"
    UPDATE_ENDPOINT = "/_update"

    def __init__(self, index_name=None, logger=None):
        """
        Initialise une instance du client OpenSearch.

        :param index_name: Le nom de l'index (optionnel, peut être ajouté plus tard).
        :param logger: L'instance de logger pour enregistrer les logs.
        """
        self.logger = logger
        self.open_search_auth = os.getenv('OPEN_SEARCH_AUTH')

        if not self.open_search_auth:
            raise OpenSearchAuthenticationError("OpenSearch authentication token not found.")

        # Initialiser le nom de l'index s'il est fourni, sinon différer cette attribution
        self.index_name = index_name
        self.base_opensearch_url = None
        if self.index_name:
            self._initialize_base_url()

        self.headers = {
            'Authorization': f'Basic {self.open_search_auth}',
            'Content-Type': 'application/json',
        }

    def _initialize_base_url(self):
        """Initialise l'URL de base pour l'index si `index_name` est défini."""
        if not self.index_name:
            raise ValueError("Index name must be defined before using OpenSearch client.")
        self.base_opensearch_url = f"{os.getenv('OPEN_SEARCH_URL')}/{self.index_name}"

    def set_index_name(self, index_name):
        """
        Définit ou change le nom de l'index après l'initialisation.

        :param index_name: Le nom de l'index à définir.
        """
        if not index_name:
            raise ValueError("Index name cannot be empty.")
        self.index_name = index_name
        self._initialize_base_url()
        if self.logger:
            self.logger.info(f"Index name set to: {self.index_name}")

    def _send_request(self, method, endpoint, data=None):
        """Generic method to send HTTP requests and handle responses."""
        if not self.index_name or not self.base_opensearch_url:
            raise ValueError("Index name must be defined before making requests.")
        url = self.base_opensearch_url + endpoint
        try:
            response = requests.request(method, url, headers=self.headers, data=json.dumps(data) if data else None)

            # Log request details for debugging
            self.logger.info(f"Sending {method} request to {url} with data: {data}")

            # Raise an exception on HTTP error responses
            if response.status_code == 401:
                raise OpenSearchAuthenticationError(f"Authentication failed: {response.text}")
            if response.status_code == 403:
                raise OpenSearchRequestError(f"Permission denied: {response.text}")
            if response.status_code >= 500:
                raise OpenSearchConnectionError(f"OpenSearch server error: {response.text}")
            if response.status_code >= 400:
                raise OpenSearchRequestError(f"Client error: {response.text}")

            self.logger.info(f"Request to {url} succeeded with status code {response.status_code}.")
            return response.json() if response.content else {}

        except requests.exceptions.Timeout as e:
            self.logger.error(f"Timeout error during request to {url}: {str(e)}")
            raise OpenSearchConnectionError(f"Timeout error during connection to OpenSearch: {str(e)}")
        except requests.exceptions.ConnectionError as e:
            self.logger.error(f"Connection error during request to {url}: {str(e)}")
            raise OpenSearchConnectionError(f"Connection error during request to OpenSearch: {str(e)}")
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Request failed to {url}: {str(e)}")
            raise OpenSearchRequestError(f"Unexpected request error: {str(e)}")

    def push_document(self, document):
        """Add a document to the OpenSearch index."""
        if not document:
            raise ValueError("Document to push cannot be empty.")
        try:
            self._send_request("POST", self.DOC_ENDPOINT, document)
        except OpenSearchException as e:
            self.logger.error(f"Failed to push document: {str(e)}")
            raise

    def search_documents(self, query):
        """Search for documents in the OpenSearch index."""
        if not query:
            raise ValueError("Search query cannot be empty.")
        try:
            return self._send_request("GET", self.SEARCH_ENDPOINT, query)
        except OpenSearchException as e:
            self.logger.error(f"Failed to search documents: {str(e)}")
            raise

    def upsert_document(self, document, _id):
        """Upsert a document in the OpenSearch index using the provided ID."""
        if not document:
            raise ValueError("Document to upsert cannot be empty.")
        if not _id:
            raise ValueError("Document ID cannot be empty.")
        try:
            url = f"{self.UPDATE_ENDPOINT}/{_id}"
            script_source = """
                if (ctx.op == 'create') {
                    ctx._source.documentIdToFilterMax = 0;
                }
            """
            for key in document:
                script_source += f"ctx._source.{key} = params.{key};\n"

            body = {
                "scripted_upsert": True,
                "script": {
                    "source": script_source,
                    "params": document,
                },
                "upsert": document,
            }
            self._send_request("POST", url, body)
        except OpenSearchException as e:
            self.logger.error(f"Failed to upsert document {_id}: {str(e)}")
            raise