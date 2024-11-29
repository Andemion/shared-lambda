# from opensearchpy import OpenSearch, RequestsHttpConnection
# from requests_aws4auth import AWS4Auth
# import boto3
import json
import os
import requests


class OpensearchClient:
    def __init__(self, index_name, logger):
        self.open_search_auth = os.getenv('OPEN_SEARCH_AUTH')
        if index_name is None:
            index_name = os.getenv('OPEN_SEARCH_INDEX')
        self.base_opensearch_url = f"{os.getenv('OPEN_SEARCH_URL')}/{index_name}"
        self.requests_headers = {
            'Authorization': 'Basic ' + self.open_search_auth,
            'Content-Type': 'application/json'
        }
        self.logger = logger

    def push_to_opensearch(self, dict_to_push):
        push_url = self.base_opensearch_url + "/_doc"
        print(f"OpenSearch push url: {push_url}")
        print(f"OpenSearch push auth: {self.open_search_auth}")
        response = requests.post(push_url, headers=self.requests_headers, data=json.dumps(dict_to_push))
        try:
            # Si la réponse est au format JSON
            self.logger.info(f"OpenSearch push json: {response.status_code}")
        except ValueError as e:
            # Si la réponse n'est pas du JSON valide
            self.logger.info(f"OpenSearch push text: {response.status_code}")

    def execute_opensearch_search_query(self, query):
        self.logger.info(f"Calling OpenSearch")

        query_url = self.base_opensearch_url + "/_search"
        query = json.dumps(query)
        response = requests.get(url=query_url, headers=self.requests_headers, data=query)
        response = response.json()

        if "aggregations" in response.keys():
            return response
        else:
            return response["hits"]["hits"]
