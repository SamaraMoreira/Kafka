import requests
from requests.auth import HTTPBasicAuth
import json
import csv
import io
import os
from dotenv import load_dotenv

# Carrega as variáveis do arquivo .env
load_dotenv()

JIRA_DOMAIN = os.getenv("JIRA_DOMAIN")
api_token = os.getenv("api_token")

headers = {
    "Accept": "application/json",
    "Content-Type": "application/json",
    "Authorization": f"Basic {api_token}"
}

DOWNLOAD_DIR = "downloads"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

# ---------------------------------------------------------
# AUXILIAR
# ---------------------------------------------------------

def _safe_parse_response(response):
    result = {
        "status_code": response.status_code,
        "ok": response.ok,
        "json": None,
        "text": response.text
    }
    if response.text.strip():
        try:
            result["json"] = response.json()
        except ValueError:
            result["json"] = None

    return result


# ---------------------------------------------------------
# FUNÇÕES JIRA
# ---------------------------------------------------------

def jira_get(issue_id: str):
    url = f"{JIRA_DOMAIN}/rest/api/3/issue/{issue_id}"
    return _safe_parse_response(requests.get(url, headers=headers))


def jira_post(body: dict):
    url = f"{JIRA_DOMAIN}/rest/api/3/issue"
    return _safe_parse_response(requests.post(url, headers=headers, data=json.dumps(body)))


def jira_put(issue_id: str, body: dict):
    url = f"{JIRA_DOMAIN}/rest/api/3/issue/{issue_id}"
    return _safe_parse_response(requests.put(url, headers=headers, data=json.dumps(body)))


# ---------------------------------------------------------
# ANEXOS
# ---------------------------------------------------------

def jira_get_attachments(issue_id: str):
    data = jira_get(issue_id)
    return data.get("json", {}).get("fields", {}).get("attachment", [])


def jira_download_attachment(content_url: str):
    headers_download = {"Authorization": f"Basic {api_token}"}
    resp = requests.get(content_url, headers=headers_download)
    return resp.content if resp.ok else None


# ---------------------------------------------------------
# PROCESSAMENTO DO CSV
# ---------------------------------------------------------

def process_csv_file(path: str):
    """Lê o CSV do disco e cria issues, aceitando ; ou , como separador."""
    created = []

    with open(path, "r", encoding="utf-8-sig") as f:
        text = f.read()

    # Detecta separador: ; ou ,
    delimiter = ";" if ";" in text.split("\n")[0] else ","

    reader = csv.DictReader(io.StringIO(text), delimiter=delimiter)

    for row in reader:
        projeto = (row.get("PROJETO") or "").strip()
        summary = (row.get("SUMMARY") or "").strip()

        if not projeto:
            print(f"[ERRO] Linha inválida (PROJETO vazio): {row}")
            continue

        body = {
            "fields": {
                "project": {"key": projeto},
                "summary": summary,
                "issuetype": {"name": "Task"},
                "description": {
                    "type": "doc",
                    "version": 1,
                    "content": [
                        {
                            "type": "paragraph",
                            "content": [{
                                "type": "text",
                                "text": "Issue criada automaticamente do CSV."
                            }]
                        }
                    ]
                }
            }
        }

        result = jira_post(body)
        created.append(result)

    return created

# ---------------------------------------------------------
# PROCESSA ISSUE DO JIRA
# ---------------------------------------------------------

def process_issue_csv(issue_id: str):
    attachments = jira_get_attachments(issue_id)

    if not attachments:
        return "Nenhum anexo encontrado."

    created = []

    for att in attachments:
        filename = att.get("filename")
        mime = att.get("mimeType")
        url = att.get("content")

        if not filename.lower().endswith(".csv"):
            print(f"Ignorando anexo não-CSV: {filename} ({mime})")
            continue

        print(f"Baixando anexo CSV: {filename} ({mime})")

        content = jira_download_attachment(url)
        if not content:
            print(f"Erro ao baixar: {filename}")
            continue

        # ✅ Salva localmente
        path = os.path.join(DOWNLOAD_DIR, filename)
        with open(path, "wb") as f:
            f.write(content)

        print(f"✅ Arquivo salvo em: {path}")

        # ✅ Processa o CSV local
        result = process_csv_file(path)
        created.extend(result)

    return created


# ---------------------------------------------------------
# EXECUTAR
# ---------------------------------------------------------

# result = process_issue_csv("KAN-1")
# print(result)


def jira_search(jql: str, max_results: int = 50, fields: str = "*all"):
    """Busca issues usando JQL via GET."""
    
    import urllib.parse

    encoded_jql = urllib.parse.quote(jql)

    url = (
        f"{JIRA_DOMAIN}/rest/api/3/search/jql"
        f"?jql={encoded_jql}"
        f"&maxResults={max_results}"
        f"&fields={fields}"
    )

    resp = requests.get(url, headers=headers)
    return _safe_parse_response(resp)

# res = jira_search("project = KAN")
# print(res)