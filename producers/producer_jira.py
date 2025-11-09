# producer_jira.py
import json
from kafka import KafkaProducer

producer = KafkaProducer(
    bootstrap_servers="localhost:9092",
    value_serializer=lambda v: json.dumps(v).encode("utf-8")
)

# --- Mensagem de criação de issue ---
create_msg = {
    "fields": {
        "project": {"key": "KAN"},
        "summary": "Issue criada via Kafka",
        "issuetype": {"name": "Task"},
        "description": {
            "type": "doc",
            "version": 1,
            "content": [
                {
                    "type": "paragraph",
                    "content": [{
                        "type": "text",
                        "text": "Issue criada automaticamente via Kafka - KAN-9"
                    }]
                }
            ]
        }
    }
}

# --- Mensagem de atualização de issue ---
update_msg = {
    "issueId": "KAN-9",  # id da issue que será atualizada
    "fields": {
        "summary": "Issue att teste",
        "description": {
            "type": "doc",
            "version": 1,
            "content": [
                {
                    "type": "paragraph",
                    "content": [{
                        "type": "text",
                        "text": "Issue atualizada  via Kafka"
                    }]
                }
            ]
        }
    }
}

# --- Enviar mensagem de criação ---
producer.send("jira.high", create_msg)
print("Mensagem de criação enviada para jira.high")

# --- Enviar mensagem de atualização ---
producer.send("jira.high", update_msg)
print("Mensagem de atualização enviada para jira.high")

producer.flush()
