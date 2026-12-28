# Radar de Ofertas 2027

Projeto de publicação de ofertas de afiliado Shopee no canal Telegram
[@radardeofertas2027](https://t.me/radardeofertas2027).

## Estado atual

- [x] Bot Telegram conectado por GitHub Actions.
- [x] Camada de validação, classificação e formatação de ofertas.
- [x] Fila de ofertas com remoção de duplicatas dentro de cada lote.
- [x] Camada de envio ao Telegram com testes usando respostas simuladas.
- [ ] Acesso à integração/API oficial Shopee (solicitação em análise).
- [ ] Adaptador oficial para obter produtos, métricas e links afiliados.
- [ ] Persistência de produtos já publicados entre execuções.
- [ ] Agendamento e publicação automática.
- [ ] Verificação independente de histórico de preços para identificar descontos reais.

## Segurança e qualidade

- Nunca coloque o token do Telegram ou credenciais Shopee no código.
- Use GitHub Actions Secrets.
- Os testes do envio usam respostas simuladas; não publicam ofertas reais.
- Não publique produto sem link de afiliado gerado por meio autorizado.
- A validação HTTPS atual não comprova que um link seja afiliado Shopee.
- Não trate o preço anterior informado pelo vendedor como prova de desconto real.
- A pontuação é uma heurística de ordenação, não uma garantia de qualidade.

## Estrutura

- `bot.py`: mensagem de teste de conexão com o Telegram.
- `ofertas.py`: validação, pontuação e formatação.
- `fila.py`: ordenação e remoção de duplicatas no lote.
- `telegram_envio.py`: envio de mensagens/ofertas ao Telegram.
- `tests/`: testes automatizados sem publicação real.

## Executar testes localmente

```bash
python -m unittest discover -s tests -v
```
