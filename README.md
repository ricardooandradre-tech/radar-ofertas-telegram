# Radar de Ofertas 2027

Projeto de publicação de ofertas de afiliado Shopee no canal Telegram
[@radardeofertas2027](https://t.me/radardeofertas2027).

## Estado atual

- [x] Bot Telegram conectado por GitHub Actions.
- [x] Validação, classificação e formatação de ofertas.
- [x] Fila com remoção de duplicatas no mesmo lote.
- [x] Histórico de URLs publicadas com validade de 30 dias.
- [x] Orquestrador que registra uma oferta somente após confirmação do Telegram.
- [x] Workflow manual que salva o histórico no próprio repositório após a execução.
- [ ] Acesso à integração/API oficial Shopee (solicitação em análise).
- [ ] Adaptador oficial para obter produtos, métricas e links afiliados.
- [ ] Agendamento automático após validação da fonte de ofertas.
- [ ] Verificação independente de histórico de preços para identificar descontos reais.

## Como funciona a persistência

O arquivo `historico_publicacoes.json` é versionado no repositório. O workflow
`Publicar ofertas aprovadas` faz checkout desse arquivo, executa
`publicar.py` e grava de volta as URLs cujo envio foi confirmado pelo Telegram.
A execução é manual e só publica se existir `ofertas_para_publicar.json`.

O arquivo de entrada ainda não é produzido automaticamente: isso depende da
integração oficial Shopee. Não coloque dados de exemplo nesse arquivo para
disparar publicações reais.

## Segurança e qualidade

- Nunca coloque o token do Telegram ou credenciais Shopee no código.
- Use GitHub Actions Secrets.
- Os testes de envio usam funções simuladas e não publicam ofertas reais.
- Não publique produto sem link de afiliado gerado por meio autorizado.
- A validação HTTPS atual não comprova que um link seja afiliado Shopee.
- Não trate o preço anterior informado pelo vendedor como prova de desconto real.
- A pontuação é uma heurística de ordenação, não uma garantia de qualidade.

## Estrutura

- `bot.py`: mensagem de teste de conexão com o Telegram.
- `ofertas.py`: validação, pontuação e formatação.
- `fila.py`: ordenação e remoção de duplicatas no lote.
- `telegram_envio.py`: envio de mensagens/ofertas ao Telegram.
- `historico.py`: registro, expiração e filtragem de links já publicados.
- `publicar.py`: publicação com registro após confirmação.
- `historico_publicacoes.json`: histórico persistente versionado.
- `tests/`: testes automatizados sem publicação real.

## Executar testes localmente

```bash
python -m unittest discover -s tests -v
```
