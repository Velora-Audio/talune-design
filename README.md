# Talune Design

> Os tokens são copiados para o [talune-app](https://github.com/Velora-Audio/talune-app) com `npm run sync:tokens`.

Fonte única de tokens, tipografia, cor, movimento e assets do Talune.

## Estrutura

| Caminho | Papel |
| --- | --- |
| `tokens/` | JSON canônico (`talune.tokens.json`) |
| `assets/` | ícones, logos e fontes |
| `generators/` | geração e validação dos tokens |
| `generated/` | `tokens.css` e `fonts.css` |
| `docs/` | princípios, cor, tipografia, movimento e acessibilidade |

## Uso

`generated/` é copiado para o app, não é dependência. Nenhuma tela declara
cor literal.

Para regenerar:

```sh
python generators/gen_css.py
python generators/validate.py
```

## Documentação

[docs/README.md](docs/README.md).

## Licença

FSL-1.1-ALv2 (source-available; cada versão vira Apache 2.0 dois anos após publicada). Ver [LICENSE](LICENSE). As fontes Geist seguem a SIL OFL 1.1.
