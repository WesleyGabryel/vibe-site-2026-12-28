# Turma Pingo · Brincadeiras na neve

[Gerar uma prévia](https://github.com/WesleyGabryel/vibe-site-2026-12-28/actions/workflows/pingo.yml) → Run workflow → tema. O resultado fica nos artefatos da execução por 14 dias. O projeto infantil é independente do Estúdio 10 e não lê chaves de redes sociais.

| Tema | Pergunta | Resposta |
|---|---|---|
| memoria | Qual cor sumiu? | Azul |
| pulo | Qual pulou mais? | Vermelha |
| tamanho | Qual é maior? | Amarela |
| posicao | Onde ela pulou? | No meio |

As prévias automáticas de 30 e 31 de dezembro de 2026 e 1 de janeiro de 2027 usam os três últimos temas, nessa ordem. A fila não repete os mesmos desenhos. O fluxo manual continua disponível. As prévias do GitHub usam voz sintética. O piloto musical foi finalizado separadamente.

## Execução local

Em Ubuntu 24.04 ou Mint 22, com Blender 4, FFmpeg, fontes DejaVu, eSpeak NG e Python 3, execute na raiz do projeto em uma pasta de trabalho limpa:

```bash
bash pingo/gerar.sh memoria
```

Os intermediários ficam em frames, line.wav, voz.wav e blender.log. A montagem substitui Pingo.mp4 e episodio.json. Cada vídeo tem 288 quadros a 12 fps, exportados em 720 × 1280. Revise a pronúncia, o enquadramento e a resposta antes de usar. O JSON define conteúdo infantil e visibilidade privada para eventual integração. Este fluxo não envia nada ao YouTube.
