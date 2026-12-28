import os
import json
import urllib.request
import urllib.error

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHANNEL = "@radardeofertas2027"

message = (
    "🤖 <b>Radar de Ofertas 2027</b>\n\n"
    "Conexão com o Telegram testada com sucesso.\n"
    "Em breve, ofertas selecionadas da Shopee."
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
    print("Mensagem de teste enviada ao canal.")
except urllib.error.HTTPError as exc:
    details = exc.read().decode("utf-8", errors="replace")
    raise RuntimeError(f"Erro do Telegram (HTTP {exc.code}): {details}") from exc
