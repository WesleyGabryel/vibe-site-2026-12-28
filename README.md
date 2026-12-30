# Giro Solto

Automação de cinco cortes por dia iniciada às **04h00 de Rondônia (08h00 UTC)**. O GitHub Actions pode iniciar com atraso. O envio acontece após cada renderização e depende das plataformas. A execução manual padrão valida a integração sem postar; escolha `publicar` e quantidade 2 apenas quando quiser uma nova rodada.

## Nichos

- Humor CLT e cotidiano
- Educação financeira
- Games e cultura gamer
- Memes e internet
- Opinião sobre tendências
- IA e tecnologia
- Curiosidades e mistérios
- Humor de relacionamento
- Histórias e reviravoltas
- Motivação prática

Cinco roteiros distintos por dia; rotação inicial, depois peso por desempenho normalizado, sem repetir título ou tema no mesmo dia. O ChatGPT atualiza dez roteiros inéditos antes da execução; sem conteúdo novo o processo não fabrica reposts. Scripts autorais, humor e comentários originais; não usar cortes de terceiros sem autorização ou licença.

- **Instagram**: solicita publicação de vídeo público na conta exata @girosoltooficial.
- **TikTok**: se a conta exata @girosoltooficial estiver conectada no perfil dedicado, entrega no inbox para aprovação final no aplicativo, respeitando o limite de cinco rascunhos em 24 horas. Não se considera publicado até o usuário concluir. Se não estiver conectado, prossegue só no Instagram.
- **YouTube**: canal infantil separado, não conectado a este fluxo. Não redirecionar para contas pessoais.
- Analytics utiliza desempenho comparável de publicações já aceitas; se faltam métricas, roda exploração. A primeira coleta entre 2 e 7 dias evita comparar vídeos recém-publicados com antigos. Sem garantia de viralização, monetização ou alcance.

## Operação

[Workflow](https://github.com/WesleyGabryel/vibe-site-2026-12-28/actions/workflows/diario.yml) · [Zernio](https://zernio.com/dashboard/posts-all)

`ZERNIO_KEY` no segredo criptografado do GitHub, com escopo de publicação, métricas e contas no perfil dedicado. Não colocar a chave no código, artefatos, logs ou chat. `MODO=previa` gera arquivos sem publicar; `revisao` salva rascunhos; `publicar` envia; `ATIVO=NAO` pausa o cron. A API pode rejeitar envios, especialmente por limites do plano; não compra plano nem altera cobrança. Confira o status por plataforma.

O cache mantém até 180 registros, sujeito à expiração. Idempotência por conta, data e posição protege contra repetição. O artefato contém roteiro e MP4 vertical. Os vídeos usam locução sintética e legendas cinéticas. O repositório e artefatos são públicos.
