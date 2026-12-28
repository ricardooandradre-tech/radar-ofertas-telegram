# Radar de Ofertas 2027

Projeto de publicação de ofertas de afiliado Shopee no canal Telegram
[@radardeofertas2027](https://t.me/radardeofertas2027).

## Estado atual

- [x] Bot Telegram conectado por GitHub Actions.
- [x] Estrutura inicial para validar, classificar e formatar ofertas.
- [ ] Acesso à integração/API oficial Shopee (solicitação em análise).
- [ ] Adaptador de dados da Shopee e geração oficial de links afiliados.
- [ ] Agendamento e publicação automática.
- [ ] Verificação independente de histórico de preços para identificar descontos reais.

## Segurança

- Nunca coloque o token do Telegram ou credenciais Shopee no código.
- Use GitHub Actions Secrets.
- Não publique produto sem link de afiliado gerado por meio autorizado.
- Não trate o preço anterior informado pelo vendedor como prova de desconto real.

## Estrutura

- `bot.py`: envio de mensagens ao Telegram.
- `ofertas.py`: validação, pontuação e formatação de ofertas.
- `tests/test_ofertas.py`: testes da camada de ofertas.

## Executar testes localmente

```bash
python -m unittest discover -s tests -v
```
