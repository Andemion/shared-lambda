import logging
import os

from requests.auth import HTTPBasicAuth
import requests
import json

from genapi.inot.genapi_api.authentification import ckeck_if_token_expired, save_access_token
from genapi.json_operations import read_json, write_in_json

#auth_data_path = os.path.join(os.path.dirname(__file__), '/tmp/genapi_api/auth_data.json')
logger = logging.getLogger(__name__)
PASSWORD = os.getenv("GENAPI_PASSWORD")
USERNAME = os.getenv("GENAPI_USERNAME")
AUTH_HOST = os.getenv("AUTH_HOST")
SCOPE = os.getenv("SCOPE")
REQUESTS_HOST = os.getenv("REQUESTS_HOST")
XAPIKEY = os.getenv("X-API-KEY")


class Auth:
    _token = None

    def __init__(self):
        Auth._token = None

    '''@staticmethod
    def get_etudes_tenant_id(numero_crpcen):
        tenant_id = None
        scopes = None
        resp = requests.get(
            '%s/api/V2/MonCompteClient/Etudes'%auth_host,
            headers=inot.auth.headers
        )
        etudes_list = resp.json()
        etude = [i for i in etudes_list if i['NumeroCRPCEN']==numero_crpcen]
        if len(etude):
            tenant_id = etude[0]['TenantId']
            #scopes = etude[0]['Scopes']
        return tenant_id'''

    @staticmethod
    def get_token(auth_host, username, password, scope, tenantId):
        logger.info("Logging in with %s::%s" % (username, '*' * (len(password) if password is not None else 0)))
        headers_h = {'Content-Type': 'application/x-www-form-urlencoded'}
        if(tenantId is not None):
            headers_h.update(
                {
                    'tenantId': str(tenantId),
                    'x-api-key': XAPIKEY
                 })
        resp = requests.post(auth_host + "/Authorization/OAuth/Token",
                     auth=HTTPBasicAuth(username, password),
                     data={'grant_type': 'client_credentials', 'scope': scope},
                     headers=headers_h
                     )
        print(json.dumps(resp.json(), indent=2))
        Auth._token = resp.json()['access_token']
        expires_in = resp.json()['expires_in']
        print("token: ", Auth._token)
        return Auth._token, expires_in

    @staticmethod
    def token(tenantId):
        #return Auth._token if(Auth._token is not None) else Auth.get_token(config.genapi['auth']['username'], config.genapi['auth']['password'], config.genapi['auth']['scope'], tenantId)
        return Auth.check_token(os.getenv("AUTH_HOST"), USERNAME, PASSWORD, SCOPE, tenantId)

    '''@property
    def headers(self):
        return {
            'Authorization': 'Bearer %s' % self.token,
            'tenantId': config.genapi['tenantId']
        }'''

    @staticmethod
    def headers(tenantId):
        return {
            'Authorization': 'Bearer %s' % Auth.token(tenantId),
            'tenantId': tenantId,
            'x-api-key': XAPIKEY,
        }


    @staticmethod
    def headersDocuments(tenantId):
        return {
            'Authorization': 'Bearer %s' % Auth.token(tenantId),
            'tenantId': tenantId,
            'x-api-key': XAPIKEY,
            'Content-Type': 'application/vnd.documentheaderdto.v2021.11.10+json'
        }

    @staticmethod
    def check_token(auth_host, username, password, scope, tenantId):
        access_token = None
        print(auth_host)
        print(username)
        print(password)
        print(scope)
        print(tenantId)
        access_token, expires_in = Auth.get_token(auth_host, username, password, scope, tenantId)
        print(access_token)
        return access_token
    '''@staticmethod
    def get_dossiers(username, password, tenantId):
        token = Auth.login_sso(config.genapi['auth']['username'], config.genapi['auth']['password'], config.genapi['auth']['scope'], config.genapi['tenantId'])
        authi = HTTPTokenAuth(scheme='Bearer')

        session = requests.session()

        logger.info("Logging in with %s::%s" % (username, '*' * (len(password) if password is not None else 0)))
        head = dict(Authorization='Bearer ' + token)
        head.update({'tenantId': str(tenantId)})#, 'Content-Type': 'application/x-www-form-urlencoded'})
        sous_dossiers = session.get("https://api-public-pprod.genapicloud.com/actes/api/v1/SousDossiers",
                                    headers=head
                                    )'''