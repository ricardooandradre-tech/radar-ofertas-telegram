import json
import os
import urllib.error
import urllib.request
from pathlib import Path

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CONFIG_PATH = Path("config/nichos.json")
API_URL = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

with CONFIG_PATH.open("r", encoding="utf-8") as file:
    config = json.load(file)

channels = [
    channel for channel in config.get("channels", [])
    if channel.get("enabled") and channel.get("telegram_channel")
]

if not channels:
    raise RuntimeError("Nenhum canal habilitado com destino Telegram configurado.")

successes = []
failures = []

for channel in channels:
    destination = channel["telegram_channel"]
    name = channel["name"]
    message = f"Oi, teste!\n\nTeste de funcionamento do canal {name}."
    payload = json.dumps({
        "chat_id": destination,
        "text": message,
        "disable_web_page_preview": True
    }).encode("utf-8")
    request = urllib.request.Request(
        API_URL,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            result = json.loads(response.read().decode("utf-8"))
        if not result.get("ok"):
            raise RuntimeError("Telegram não confirmou o envio.")
        successes.append(destination)
        print(f"ENVIADO: {destination} ({name})")
    except (urllib.error.HTTPError, urllib.error.URLError, RuntimeError) as exc:
        detail = ""
        if isinstance(exc, urllib.error.HTTPError):
            detail = exc.read().decode("utf-8", errors="replace")
        failures.append((destination, str(exc), detail))
        print(f"FALHOU: {destination} ({name}) — {exc} {detail}")

print(f"RESUMO: {len(successes)} enviados; {len(failures)} falharam.")
if failures:
    raise SystemExit(1)
