# producer_assets.py
import json
from kafka import KafkaProducer

producer = KafkaProducer(
    bootstrap_servers="localhost:9092",
    value_serializer=lambda v: json.dumps(v).encode("utf-8")
)

# --- Mensagem de criação (create) ---
create_msg = {
    "objectTypeId": "10",
    "attributes": [
        {
            "objectTypeAttributeId": "100",
            "objectAttributeValues": [
                {"value": "Kakfkinha"}
            ]
        }
    ]
}

# --- Mensagem de atualização (update) ---
update_msg = {
    "objectId": "41",  # ID do asset a ser atualizado
    "objectTypeId": "10",
    "attributes": [
        {
            "objectTypeAttributeId": "100",
            "objectAttributeValues": [
                {"value": "Kakfkinha atualizado"}
            ]
        }
    ]
}

# Enviando mensagens
producer.send("assets.high", create_msg)
producer.send("assets.high", update_msg)

producer.flush()

print("✅ Mensagens de criação e atualização enviadas para o tópico assets.high")
