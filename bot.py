import os
import json
import urllib.request
import urllib.error

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
API_URL = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

# Mensagens demonstrativas: nenhum produto, preço, desconto ou dado comercial é real.
offers = {
    "@RadarCasaTecnologia2": (
        "🏠 <b>SIMULAÇÃO DE OFERTA — NÃO É PROMOÇÃO REAL</b>\n\n"
        "<b>Fechadura digital</b>\n"
        "Preço ilustrativo: de R$ 399,90 por R$ 249,90\n"
        "Desconto ilustrativo: 37%\n\n"
        "Produto e valores fictícios. Sem link de compra.\n"
        "Aguardando integração oficial com a Shopee."
    ),
    "@RadarFerramentas2": (
        "🧰 <b>SIMULAÇÃO DE OFERTA — NÃO É PROMOÇÃO REAL</b>\n\n"
        "<b>Parafusadeira elétrica</b>\n"
        "Preço ilustrativo: de R$ 299,90 por R$ 189,90\n"
        "Desconto ilustrativo: 37%\n\n"
        "Produto e valores fictícios. Sem link de compra.\n"
        "Aguardando integração oficial com a Shopee."
    ),
    "@RadarTecnologia2": (
        "💻 <b>SIMULAÇÃO DE OFERTA — NÃO É PROMOÇÃO REAL</b>\n\n"
        "<b>Fone Bluetooth</b>\n"
        "Preço ilustrativo: de R$ 159,90 por R$ 79,90\n"
        "Desconto ilustrativo: 50%\n\n"
        "Produto e valores fictícios. Sem link de compra.\n"
        "Aguardando integração oficial com a Shopee."
    ),
    "@RadarAutomotivo2": (
        "🚗 <b>SIMULAÇÃO DE OFERTA — NÃO É PROMOÇÃO REAL</b>\n\n"
        "<b>Kit de limpeza automotiva</b>\n"
        "Preço ilustrativo: de R$ 129,90 por R$ 69,90\n"
        "Desconto ilustrativo: 46%\n\n"
        "Produto e valores fictícios. Sem link de compra.\n"
        "Aguardando integração oficial com a Shopee."
    ),
}

sent = []
errors = []

for channel, message in offers.items():
    payload = json.dumps({
        "chat_id": channel,
        "text": message,
        "parse_mode": "HTML",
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
        sent.append(channel)
        print(f"Mensagem de simulação enviada para {channel}.")
    except (urllib.error.HTTPError, urllib.error.URLError, RuntimeError) as exc:
        detail = ""
        if isinstance(exc, urllib.error.HTTPError):
            detail = exc.read().decode("utf-8", errors="replace")
        errors.append((channel, f"{exc} {detail}".strip()))
        print(f"Falha ao enviar para {channel}: {exc} {detail}")

print(f"Resumo: {len(sent)} enviados; {len(errors)} falhas.")
if errors:
    raise SystemExit(1)
