# Radar de Ofertas 2027

Projeto de publicação de ofertas da Shopee em canais Telegram da marca **Achadinhos Shopee**.

## Estado atual

- [x] Bot Telegram conectado; sete destinos testados com sucesso.
- [x] Validação, classificação, pontuação e formatação de ofertas.
- [x] Aceita link afiliado oficial ou link comum do produto na Shopee.
- [x] Fila, deduplicação e histórico de publicações por URL.
- [x] Roteamento multicanal por nicho, com retenção de produtos ambíguos.
- [x] Critérios iniciais: 50 vendas/30 dias, avaliação 4,5/5 e desconto informado entre 15% e 70%.
- [x] Simulação manual sem envio ao Telegram e sem alteração do histórico.
- [x] Workflow manual de publicação com relatório resumido na execução e artefato baixável; sem agendamento automático.
- [ ] Fonte automática de ofertas / integração oficial Shopee.
- [ ] Verificação independente do histórico de preços.

## Política temporária de links

Enquanto o acesso de afiliado da Shopee não estiver disponível, o projeto pode publicar usando **link comum do produto**. A mensagem será identificada como “Ver produto na Shopee”. Quando houver link afiliado oficial, ele terá prioridade e a mensagem será “Ver oferta na Shopee”.

Links comuns não geram comissão para o projeto. A ausência de link afiliado não elimina a exigência de um link HTTPS válido da Shopee. Links de outros domínios são recusados.

## Nichos e canais

A configuração dos **8 nichos** está em `config/nichos.json`. Há nove destinos configurados: Casa Inteligente & Eletro, Ferramentas, Tecnologia, Automotivo, Moda & Acessórios, Beleza, Pet, Fitness & Esportes e Vinhos & Suco de Uva. Os sete primeiros já tiveram envio de teste; os dois últimos foram configurados posteriormente.

1. Achadinhos Shopee Casa Inteligente & Eletro — prioridade 1.
2. Achadinhos Shopee Ferramentas — prioridade 2.
3. Achadinhos Shopee Tecnologia — prioridade 3.
4. Achadinhos Shopee Automotivo — prioridade 4.
5. Achadinhos Shopee Moda & Acessórios — prioridade 5.
6. Achadinhos Shopee Beleza — prioridade 6.
7. Achadinhos Shopee Pet — prioridade 7.
8. Achadinhos Shopee Fitness & Esportes — prioridade 8.
9. Achadinhos Shopee Vinhos & Suco de Uva — prioridade 9.

Gamer, Papelaria & Escritório e Mercado & Economia foram retirados da configuração. O roteamento usa palavras-chave normalizadas; itens ambíguos ou sem nicho identificado ficam retidos.

## Triagem e simulação

Os filtros iniciais retêm ofertas com menos de 50 vendas nos últimos 30 dias, avaliação abaixo de 4,5/5, sem preço anterior ou com desconto informado fora da faixa de 15% a 70%. Esses limites são parâmetros operacionais, não garantias de qualidade.

O desconto é exibido como **informado e ainda não verificado independentemente**. O preço anterior fornecido pela fonte não prova que houve redução real.

O workflow `Simular ofertas (sem publicar)` analisa `ofertas_para_publicar.json`, classifica e mostra o que seria elegível ou retido. Não envia mensagens nem modifica o histórico.

## Publicação e persistência

O workflow `Publicar ofertas aprovadas` executa `publicar.py` e grava no histórico as URLs cujo envio foi confirmado pelo Telegram. Cada execução gera um relatório com entradas, links afiliados/comuns, publicações confirmadas e retenções/falhas reportadas; o relatório aparece no resumo do GitHub Actions e fica disponível como artefato por 30 dias. A execução é manual e só publica se existir `ofertas_para_publicar.json`.

O arquivo de entrada ainda não é produzido automaticamente. Portanto, a aceitação de links comuns resolve a exigência do link afiliado, mas **não cria uma fonte automática de produtos**. Não há coleta nem publicação contínua até integrar uma fonte de ofertas confiável.

## Segurança e qualidade

- Nunca coloque token do Telegram ou credenciais Shopee no código; use GitHub Actions Secrets.
- Links comuns devem pertencer aos domínios HTTPS permitidos da Shopee.
- Links afiliados continuam exigindo origem oficial declarada e domínio permitido.
- A validação de domínio não comprova autenticidade comercial nem que um link pertence à conta de afiliado.
- A pontuação é heurística, não garantia de venda.
- Não agendar publicação antes de implementar e validar a fonte de ofertas.

## Estrutura

- `bot.py`: teste de conexão com Telegram.
- `ofertas.py`: validação, pontuação e formatação.
- `criterios.py`: filtros mínimos de qualidade.
- `fila.py`: ordenação e remoção de duplicatas.
- `telegram_envio.py`: envio ao Telegram.
- `historico.py`: registro e deduplicação de URLs.
- `publicar.py`: publicação e distribuição multicanal.
- `simular.py`: análise sem publicar.
- `roteamento.py`: classificação por nicho.
- `tests/`: testes automatizados sem publicação real.

## Testes locais

```bash
python -m unittest discover -s tests -v
```
