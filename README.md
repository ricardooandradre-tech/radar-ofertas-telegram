# Radar de Ofertas 2027

Projeto de publicação de ofertas de afiliado Shopee em canais Telegram da marca
**Achadinhos Shopee**.

## Estado atual

- [x] Bot Telegram conectado por GitHub Actions.
- [x] Validação, classificação e formatação de ofertas.
- [x] Fila com remoção de duplicatas no mesmo lote.
- [x] Histórico de URLs publicadas com validade de 30 dias.
- [x] Orquestrador que registra uma oferta somente após confirmação do Telegram.
- [x] Roteamento multicanal por nicho, com retenção de produtos ambíguos.
- [x] Sete destinos Telegram configurados e testados; Fitness & Esportes ainda sem canal.
- [x] Workflow manual que salva o histórico no próprio repositório após a execução.
- [x] Bloqueio de links fora dos domínios Shopee permitidos e exigência de origem identificada como API oficial.
- [ ] Acesso à integração/API oficial Shopee (solicitação em análise).
- [ ] Adaptador oficial para obter produtos, métricas e links afiliados.
- [ ] Agendamento automático após validação da fonte de ofertas.
- [ ] Verificação independente de histórico de preços para identificar descontos reais.

## Nichos e canais

A configuração dos **8 nichos** está em `config/nichos.json`. O projeto usa um único bot para distribuir ofertas em canais Telegram separados. Há sete destinos configurados e testados: Casa Inteligente & Eletro, Ferramentas, Tecnologia, Automotivo, Moda & Acessórios, Beleza e Pet. Fitness & Esportes ainda está sem destino.

Nomes padronizados: todos os canais usam a marca **Achadinhos Shopee + nome do nicho**.

1. Achadinhos Shopee Casa Inteligente & Eletro — prioridade 1; unifica os antigos nichos Casa Inteligente e Casa & Eletro.
2. Achadinhos Shopee Ferramentas — prioridade 2.
3. Achadinhos Shopee Tecnologia — prioridade 3.
4. Achadinhos Shopee Automotivo — prioridade 4.
5. Achadinhos Shopee Moda & Acessórios — prioridade 5.
6. Achadinhos Shopee Beleza — prioridade 6.
7. Achadinhos Shopee Pet — prioridade 7.
8. Achadinhos Shopee Fitness & Esportes — prioridade 8.

Gamer, Papelaria & Escritório e Mercado & Economia foram retirados da configuração.

O roteamento usa correspondência de palavras-chave normalizadas e prioriza o termo mais específico. Se houver empate entre nichos ou nenhuma correspondência, o produto fica retido para revisão, em vez de ser enviado ao canal errado. Essa classificação inicial deve ser refinada com dados reais. A criação de canais e a associação do bot ainda precisam ser feitas no Telegram; a Bot API não oferece uma operação comum para o bot criar canais por conta própria.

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
- Links só passam pela validação quando a origem é marcada como `api_oficial_shopee`
  e o host pertence à lista restrita em `ofertas.py`. Essa marcação deve ser
  definida exclusivamente pelo adaptador após validar a resposta oficial.
- A validação de domínio não prova, sozinha, que o link pertence à conta de afiliado.
- Não trate o preço anterior informado pelo vendedor como prova de desconto real.
- A pontuação é uma heurística de ordenação, não uma garantia de qualidade.

## Estrutura

- `bot.py`: mensagem de teste de conexão com o Telegram.
- `ofertas.py`: validação, pontuação e formatação.
- `fila.py`: ordenação e remoção de duplicatas no lote.
- `telegram_envio.py`: envio de mensagens/ofertas ao Telegram.
- `historico.py`: registro, expiração e filtragem de links já publicados.
- `publicar.py`: publicação com registro após confirmação e distribuição multicanal.
- `roteamento.py`: classificação conservadora de produtos por nicho.
- `historico_publicacoes.json`: histórico persistente versionado.
- `tests/`: testes automatizados sem publicação real.

## Executar testes localmente

```bash
python -m unittest discover -s tests -v
```
