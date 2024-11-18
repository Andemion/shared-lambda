import os
import requests
import json

ES_URL = os.getenv('OPEN_SEARCH_URL')
ELASTIC_AUTH = os.getenv('OPEN_SEARCH_AUTH')

HEADER = {
    'Content-Type': 'application/json',
    'Authorization': f"Basic {ELASTIC_AUTH}"
}


def call_2_es(query, es_index):

    query = json.dumps(query)
    url = ES_URL + es_index + "/_search"
    response = requests.get(url=url, headers=HEADER, data=query)
    result = get_hits_hits(response.json())

    return result


def get_hits_hits(response):

    hit_pages = {}

    if isinstance(response, dict):
        hit_pages = response["hits"]["hits"]
    elif isinstance(response, list):
        hit_pages = response[0]["hits"]["hits"]

    return hit_pages
