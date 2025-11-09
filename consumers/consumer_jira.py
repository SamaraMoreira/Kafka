# consumer_jira.py
import json
from kafka import KafkaConsumer
from connectors.jira import jira_post, jira_put  # jira_put deve ser implementada

consumer = KafkaConsumer(
    "jira.high",
    bootstrap_servers="localhost:9092",
    auto_offset_reset="earliest",
    enable_auto_commit=False,
    group_id="jira-consumer-group-high"
)

print("✅ Consumidor iniciado. Aguardando mensagens...")

for message in consumer:
    raw_value = message.value
    if not raw_value:
        print("Mensagem vazia recebida, ignorando...")
        continue

    try:
        body = json.loads(raw_value.decode("utf-8"))
    except json.JSONDecodeError as e:
        print(f"Erro ao decodificar JSON: {e}, mensagem: {raw_value}")
        continue

    print(f"Mensagem recebida: {body}")

    # --- Lógica de create ou update ---
    if "issueId" in body:  # Se tiver issueId, é atualização
        print("🔄 Atualizando issue no Jira...")
        result = jira_put(issue_id=body["issueId"], body=body)
        action = "atualizada"
    else:  # Caso contrário, é criação
        print("🔄 Criando issue no Jira...")
        result = jira_post(body)
        action = "criada"

    # --- Processamento do resultado ---
    if result["ok"]:
        print(f"✅ Issue {action} com sucesso!")
        if action == "criada":
            print("ID:", result["json"]["key"])
        consumer.commit()
        print("💾 Offset commitado com sucesso.")
    else:
        print(f"Erro ao {action} issue:", result["text"])
        print("Mensagem NÃO commitada. Será reprocessada.")
