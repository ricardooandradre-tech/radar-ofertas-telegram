# Radar de Ofertas 2027

Projeto de publicação de ofertas de afiliado Shopee em canais Telegram da marca
**Achadinhos Shopee**.

## Estado atual

- [x] Bot Telegram conectado por GitHub Actions; sete destinos testados com sucesso.
- [x] Validação, classificação, pontuação e formatação de ofertas.
- [x] Fila com remoção de duplicatas no mesmo lote.
- [x] Histórico de URLs publicadas com validade de 30 dias.
- [x] Orquestrador que registra uma oferta somente após confirmação do Telegram.
- [x] Roteamento multicanal por nicho, com retenção de produtos ambíguos.
- [x] Critérios mínimos de triagem: 50 vendas/30 dias, avaliação 4,5/5 e desconto informado entre 15% e 70%.
- [x] Simulação manual sem envio ao Telegram e sem alteração do histórico.
- [x] Workflow manual de publicação; permanece sem agendamento e só publica com arquivo de ofertas presente.
- [ ] Acesso à integração/API oficial Shopee (solicitação em análise).
- [ ] Adaptador oficial para obter produtos, métricas e links afiliados.
- [ ] Verificação independente de histórico de preços para confirmar descontos reais.
- [ ] Agendamento automático após validação da fonte de ofertas.

## Nichos e canais

A configuração dos **8 nichos** está em `config/nichos.json`. O projeto usa um único bot para distribuir ofertas em canais Telegram separados. Há sete destinos configurados e testados: Casa Inteligente & Eletro, Ferramentas, Tecnologia, Automotivo, Moda & Acessórios, Beleza e Pet. Fitness & Esportes ainda está sem destino.

Nomes padronizados: todos os canais usam a marca **Achadinhos Shopee + nome do nicho**.

1. Achadinhos Shopee Casa Inteligente & Eletro — prioridade 1.
2. Achadinhos Shopee Ferramentas — prioridade 2.
3. Achadinhos Shopee Tecnologia — prioridade 3.
4. Achadinhos Shopee Automotivo — prioridade 4.
5. Achadinhos Shopee Moda & Acessórios — prioridade 5.
6. Achadinhos Shopee Beleza — prioridade 6.
7. Achadinhos Shopee Pet — prioridade 7.
8. Achadinhos Shopee Fitness & Esportes — prioridade 8.

Gamer, Papelaria & Escritório e Mercado & Economia foram retirados da configuração.

O roteamento usa correspondência de palavras-chave normalizadas e prioriza o termo mais específico. Se houver empate entre nichos ou nenhuma correspondência, o produto fica retido para revisão. Os critérios comerciais atuais são filtros iniciais e podem ser ajustados com dados reais.

## Triagem e simulação

O módulo `criterios.py` retém ofertas com menos de 50 vendas nos últimos 30 dias, avaliação abaixo de 4,5/5, sem preço anterior ou com desconto informado fora da faixa de 15% a 70%. Esses números são parâmetros iniciais, não garantias de qualidade comercial.

O desconto é exibido como **informado e ainda não verificado independentemente**. O preço anterior fornecido pelo vendedor não prova que houve redução real. Para afirmar desconto real, será necessária uma fonte confiável de histórico de preços.

O workflow `Simular ofertas (sem publicar)` pode ser executado manualmente no GitHub Actions. Ele analisa `ofertas_para_publicar.json`, classifica e mostra o que seria elegível ou retido. Não envia mensagens, não usa o token do Telegram e não modifica o histórico.

## Publicação e persistência

O arquivo `historico_publicacoes.json` é versionado no repositório. O workflow
`Publicar ofertas aprovadas` executa `publicar.py` e grava de volta as URLs cujo
envio foi confirmado pelo Telegram. A execução é manual e só publica se existir
`ofertas_para_publicar.json`.

O arquivo de entrada ainda não é produzido automaticamente: isso depende da
integração oficial Shopee. Não coloque dados de exemplo nesse arquivo para
disparar publicações reais.

## Segurança e qualidade

- Nunca coloque o token do Telegram ou credenciais Shopee no código.
- Use GitHub Actions Secrets.
- Links só passam pela validação quando a origem é marcada como `api_oficial_shopee` e o host pertence à lista restrita em `ofertas.py`.
- A validação de domínio não prova, sozinha, que o link pertence à conta de afiliado.
- A pontuação é uma heurística de ordenação, não uma garantia de qualidade.
- A automação não deve ser agendada nem publicar ofertas reais até a integração oficial e a validação de dados estarem concluídas.

## Estrutura

- `bot.py`: mensagem de teste de conexão com o Telegram.
- `ofertas.py`: validação, pontuação e formatação.
- `criterios.py`: filtros mínimos de qualidade.
- `fila.py`: ordenação e remoção de duplicatas no lote.
- `telegram_envio.py`: envio de mensagens/ofertas ao Telegram.
- `historico.py`: registro, expiração e filtragem de links já publicados.
- `publicar.py`: publicação com registro após confirmação e distribuição multicanal.
- `simular.py`: análise sem publicar.
- `roteamento.py`: classificação conservadora de produtos por nicho.
- `historico_publicacoes.json`: histórico persistente versionado.
- `tests/`: testes automatizados sem publicação real.

## Executar testes localmente

```bash
python -m unittest discover -s tests -v
```
