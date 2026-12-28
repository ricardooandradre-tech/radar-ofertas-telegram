import os
import json
import urllib.request
import urllib.error
from html import escape

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHANNEL = "@radardeofertas2027"

# Oferta fictícia, apenas para validar a aparência da publicação no canal.
message = (
    "🧪 <b>OFERTA DE TESTE — NÃO É UMA PROMOÇÃO REAL</b>\n\n"
    "🎧 <b>Fone Bluetooth (produto fictício)</b>\n"
    "De: <s>R$ 199,90</s>\n"
    "Por: <b>R$ 99,90</b>\n"
    "🏷️ Desconto simulado: <b>50%</b>\n"
    "⭐ Avaliação ilustrativa: 4,8/5\n"
    "📦 Vendas ilustrativas: 1.250\n\n"
    "🔗 Link de teste: https://shopee.com.br/\n\n"
    "Esta mensagem serve somente para testar o formato no Telegram. "
    "Preço, desconto, avaliação, vendas e produto são fictícios."
)

url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
payload = json.dumps({
    "chat_id": CHANNEL,
    "text": message,
    "parse_mode": "HTML",
    "disable_web_page_preview": True
}).encode("utf-8")

request = urllib.request.Request(
    url,
    data=payload,
    headers={"Content-Type": "application/json"},
    method="POST"
)

try:
    with urllib.request.urlopen(request, timeout=20) as response:
        result = json.loads(response.read().decode("utf-8"))
    if not result.get("ok"):
        raise RuntimeError("Telegram não confirmou o envio.")
    print("Mensagem de oferta simulada enviada ao canal.")
except urllib.error.HTTPError as exc:
    details = exc.read().decode("utf-8", errors="replace")
    raise RuntimeError(f"Erro do Telegram (HTTP {exc.code}): {details}") from exc
