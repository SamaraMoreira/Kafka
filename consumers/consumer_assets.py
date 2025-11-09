import json
from kafka import KafkaConsumer
from connectors.assets import create_asset, update_asset  # suas funções

consumer = KafkaConsumer(
    "assets.high",  # seu tópico
    bootstrap_servers="localhost:9092",
    auto_offset_reset="earliest",
    enable_auto_commit=False,  # melhor controlar manualmente
    group_id="assets-consumer-group-high"
)

print("✅ Consumidor iniciado. Aguardando mensagens...")

for message in consumer:
    raw_value = message.value
    if not raw_value:
        print("⚠️ Mensagem vazia recebida, ignorando...")
        continue

    try:
        body = json.loads(raw_value.decode("utf-8"))
    except json.JSONDecodeError as e:
        print(f"❌ Erro ao decodificar JSON: {e}, mensagem: {raw_value}")
        continue

    print(f"Mensagem recebida: {body}")

    # Verifica se é update ou create
    object_id = body.get("objectId")
    if object_id:
        print(f"🔄 Atualizando Asset {object_id} via API...")
        result = update_asset(object_id, body)
    else:
        print("🔄 Criando Asset via API...")
        result = create_asset(body)

    # Controle de commit
    if result.get("ok"):
        print("✅ Operação realizada com sucesso!")
        if "json" in result and "id" in result["json"]:
            print("ID do Asset:", result["json"]["id"])
        consumer.commit()
        print("💾 Offset commitado com sucesso.")
    else:
        print("❌ Erro ao processar Asset:", result.get("text", "Sem detalhes"))
        print("⚠️ Mensagem NÃO commitada. Será reprocessada.")
