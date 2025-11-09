import requests
import base64
import json
import os
from dotenv import load_dotenv

# Carrega as variáveis do arquivo .env
load_dotenv()
# ============================================
# CONFIGURAÇÃO
# ============================================

BASE_URL = os.getenv("BASE_URL")
api_token = os.getenv("api_token")


WORKSPACE = os.getenv("WORKSPACE")


HEADERS = {
    "Authorization": f"Basic {api_token}",
    "Accept": "application/json",
    "Content-Type": "application/json"
}

# ============================================
# GET - Buscar objeto por ID
# ============================================

def get_asset_by_id(object_id: str):
    url = f"{BASE_URL}/jsm/assets/workspace/{WORKSPACE}/v1/object/{object_id}"

    response = requests.get(url, headers=HEADERS)

    try:
        return {
            "status_code": response.status_code,
            "ok": response.ok,
            "json": response.json()
        }
    except:
        return {
            "status_code": response.status_code,
            "ok": response.ok,
            "text": response.text
        }

# ============================================
# POST - Buscar usando AQL
# ============================================

def get_assets_by_aql(aql: str):
    url = f"{BASE_URL}/jsm/assets/workspace/{WORKSPACE}/v1/object/aql"

    payload = {
        "qlQuery": aql,
        "resultPerPage": 1000
    }

    response = requests.post(url, headers=HEADERS, json=payload)

    try:
        return {
            "status_code": response.status_code,
            "ok": response.ok,
            "json": response.json()
        }
    except:
        return {
            "status_code": response.status_code,
            "ok": response.ok,
            "text": response.text
        }

# ============================================
# POST - Criar objeto
# ============================================

def create_asset(body: dict):
    url = f"{BASE_URL}/jsm/assets/workspace/{WORKSPACE}/v1/object/create"

    response = requests.post(url, headers=HEADERS, json=body)

    try:
        return {
            "status_code": response.status_code,
            "ok": response.ok,
            "json": response.json()
        }
    except:
        return {
            "status_code": response.status_code,
            "ok": response.ok,
            "text": response.text
        }

# ============================================
# PUT - Atualizar objeto
# ============================================

def update_asset(object_id: str, body: dict):
    url = f"{BASE_URL}/jsm/assets/workspace/{WORKSPACE}/v1/object/{object_id}"

    response = requests.put(url, headers=HEADERS, json=body)

    try:
        return {
            "status_code": response.status_code,
            "ok": response.ok,
            "json": response.json()
        }
    except:
        return {
            "status_code": response.status_code,
            "ok": response.ok,
            "text": response.text
        }


# ============================================
# TESTANDO
# ============================================

def list_all_assets():
    """
    Lista todos os objetos do Jira Assets usando AQL.
    """
    url = f"{BASE_URL}/rest/servicedeskapi/assets/workspace/{WORKSPACE}/v1/object/aql"


    print(url)
    payload = {
        "qlQuery": "objectType IS NOT EMPTY",
        "resultPerPage": 100,
        "startIndex": 0
    }

    response = requests.post(url, headers=HEADERS, json=payload)

    try:
        return {
            "status_code": response.status_code,
            "ok": response.ok,
            "json": response.json() if response.ok else None,
            "text": response.text
        }
    except:
        return {
            "status_code": response.status_code,
            "ok": response.ok,
            "text": response.text
        }
# print(list_all_assets())
