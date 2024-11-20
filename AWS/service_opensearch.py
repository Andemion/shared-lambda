# from opensearchpy import OpenSearch, RequestsHttpConnection
# from requests_aws4auth import AWS4Auth
# import boto3
import json
import os

import requests


class OpensearchClient:
    def __init__(self, index_name):
        self.open_search_auth = os.getenv('OPEN_SEARCH_AUTH')
        self.opensearch_url = f"{os.getenv('OPEN_SEARCH_URL')}/{index_name}/"
        self.requests_headers = {
            'Authorization': 'Basic ' + self.open_search_auth,
            'Content-Type': 'application/json'
        }

    def push_to_opensearch(self, dict_to_push):
        response = requests.post(self.opensearch_url, headers=self.requests_headers, data=json.dumps(dict_to_push))
        print(f"OpenSearch push response: {response}")

    def execute_opensearch_search_query(self, query):
        query = json.dumps(query)
        response = requests.get(url=self.opensearch_url, headers=self.requests_headers, data=query)
        response = response.json()

        if isinstance(response, dict):
            result = response["hits"]["hits"]
        elif isinstance(response, list):
            result = response[0]["hits"]["hits"]
        else:
            result = response

        return result
