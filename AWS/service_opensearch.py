# from opensearchpy import OpenSearch, RequestsHttpConnection
# from requests_aws4auth import AWS4Auth
# import boto3
import json
import os
import requests


class OpensearchClient:
    def __init__(self, index_name, logger):
        self.open_search_auth = os.getenv('OPEN_SEARCH_AUTH')
        if index_name == "":
            index_name = os.getenv('OPEN_SEARCH_INDEX')
        self.base_opensearch_url = f"{os.getenv('OPEN_SEARCH_URL')}/{index_name}"
        self.requests_headers = {
            'Authorization': 'Basic ' + self.open_search_auth,
            'Content-Type': 'application/json'
        }
        self.logger = logger

    def push_to_opensearch(self, dict_to_push):
        push_url = self.base_opensearch_url + "/_doc"

        response = requests.post(push_url, headers=self.requests_headers, data=json.dumps(dict_to_push))
        if response.status_code != 200 and response.status_code != 201:
            raise Exception(f"OpenSearch error response status {response.status_code}. Error : {response.text}")

        self.logger.info(f"OpenSearch response code : {response.status_code}")

    def execute_opensearch_search_query(self, query):
        self.logger.info(f"Sending search query to OpenSearch : {json.dumps(query)}")

        query_url = self.base_opensearch_url + "/_search"
        query = json.dumps(query)
        response = requests.get(url=query_url, headers=self.requests_headers, data=query)
        response = response.json()

        if "error" in response:
            return {"error": True, "message": response["error"]["root_cause"]}
        elif "aggregations" in response.keys():
            return response
        else:
            return response["hits"]["hits"]
