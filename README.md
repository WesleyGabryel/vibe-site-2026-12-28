# Estúdio 10

Um vídeo vertical por dia, em português brasileiro. A primeira execução gera uma prévia. Sem contas conectadas, nenhum vídeo sai para as redes.

**[Abrir episódios e executar](https://github.com/WesleyGabryel/vibe-site-2026-12-28/actions/workflows/diario.yml)** · [Conectar contas no Zernio](https://zernio.com) · [Segredos](https://github.com/WesleyGabryel/vibe-site-2026-12-28/settings/secrets/actions) · [Variáveis](https://github.com/WesleyGabryel/vibe-site-2026-12-28/settings/variables/actions)

## Primeiros passos pelo celular

1. Abra Actions → Estúdio 10. Na execução concluída, baixe o artefato episodio. Ele inclui o MP4 e o roteiro. O resumo da execução mostra os resultados por nicho.
2. No Zernio, crie um perfil dedicado com uma conta de cada rede, Instagram profissional, canal do YouTube e TikTok. Verifique o custo e a disponibilidade de publicação e Analytics no seu plano. Use uma chave limitada a esse perfil.
3. No GitHub, em Settings → Secrets and variables → Actions → Secrets → New repository secret, salve ZERNIO_KEY com a chave de API do Zernio. Nunca coloque chaves no código, no chat ou em Variables.
4. Na aba Variables, crie MODO com o valor revisao. Execute Run workflow. Confira a conta, a narração e os fatos no rascunho do Zernio. Para alimentar as métricas, publique o próprio rascunho, sem criar outra postagem.
5. Apenas quando quiser liberar envios públicos automáticos, altere MODO para publicar. O próximo episódio irá para Instagram e YouTube públicos e para a caixa de entrada do TikTok, onde você conclui a postagem. O canal é destinado a adultos. Para manter controle editorial, continue em revisao.

| Variável | Efeito |
|---|---|
| MODO ausente ou previa | Só gera o arquivo no GitHub |
| MODO = revisao | Envia ao Zernio como rascunho, sem publicar |
| MODO = publicar | Solicita postagem pública no Instagram e YouTube e rascunho no TikTok |
| ATIVO = NAO | Pausa o agendamento. Execuções manuais continuam disponíveis |

Agendamento às 14h17 em Rondônia (18h17 UTC), sujeito à fila do GitHub. Alterar o arquivo do workflow dispara uma prévia. O roteiro usa GitHub Models e o token temporário do Actions com models:read, sujeito a disponibilidade e cotas. Se o modelo não responder em JSON válido, o sistema usa um dos dez roteiros de pilotos.py. Se aquele roteiro já estiver no histórico, a execução falha em vez de repetir o episódio. Procure o aviso "Usando roteiro de reserva" no log. A voz é sintética do eSpeak NG. O vídeo usa gráficos animados e legendas por cena a 720 × 1280, 30 fps. Não inclui filmagens ou imagens de produtos.

## Experimento

Achadinhos • IA e tecnologia • Educação financeira • Curiosidades e mistérios • História • Psicologia • Academia • Histórias bíblicas • Terror • Motivação

O primeiro ciclo reserva um episódio para cada tema. Prévias não contam no ciclo conectado. Depois, a cada quatro escolhas, uma retoma o tema há mais tempo sem teste. As outras priorizam o melhor índice sem repetir o tema anterior. Sem dados há rotação. Um rascunho criado conta na rotação, mesmo que não seja publicado.

O índice usa os últimos 40 episódios e normaliza por rede. A primeira medição disponível entre dois e sete dias após a publicação registra o logaritmo de visualizações (ou reproduções, impressões, alcance), com bônus limitado por curtidas, comentários e compartilhamentos. Duas observações neutras reduzem o peso de amostras pequenas. Sem métricas vinculadas ao ID do post, inclusive em alguns rascunhos do TikTok, a rede fica fora da média. O índice não mede receita, retenção ou tendências externas.

## Operação e limites

- Este repositório é público. Trate artefatos, cache e resumos como públicos. Não use dados privados. Os arquivos do episódio expiram após sete dias. O histórico de até 120 edições fica no cache do Actions e pode ser perdido por expiração ou remoção.
- Antes de repetir uma falha, confira a fila do Zernio. A chave diária de idempotência reduz duplicatas. Aceitação da requisição não garante publicação. Confira o resultado de cada rede no Zernio.
- A falta de permissão de Analytics pode interromper a próxima execução. Confira o plano e as contas vinculadas. Use previa para testar sem API social.
- A geração automática pode errar. Confira fontes, direitos autorais e divulgações de publicidade antes de aprovar. Sem links de afiliado automáticos, promessas de renda ou garantia de monetização.
- Para rodar localmente em Ubuntu ou Mint, instale ffmpeg, espeak-ng, fonts-dejavu-core e python3-pil. Execute `/usr/bin/python3 -m unittest` e depois `/usr/bin/python3 studio.py` com MODELS_TOKEN no ambiente. O diretório studio é ignorado pelo Git.

[Publicação](https://docs.zernio.com/v2/posts/create-post) · [TikTok](https://docs.zernio.com/platforms/tiktok/posts) · [Métricas](https://docs.zernio.com/multi-tenant/analytics)
