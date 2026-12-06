# Talune Design

> Repositório privado: https://github.com/Velora-Audio/talune-design

Fonte única de tokens, tipografia, cor, movimento e assets do Talune.

## Estado

Tokens v3 definidos; geradores e exportação CSS implementados (`generators/`,
`generated/`). Kit de componentes em `docs/specs/components.md`.

## Estrutura

```
tokens/      JSON canônico (`tokens/talune.tokens.json` + overrides em `tokens/platform/`)
assets/      ícones, logos e splash
generators/  `gen_tokens.py` (XAML/Swift/Compose), `gen_css.py` (CSS), `validate.py`
generated/   `tokens.css`, `fonts.css` (consumidos pelo app via `client/scripts/sync-tokens.mjs`)
docs/        princípios, tokens e acessibilidade
```

## Uso

Cada app gera seus artefatos a partir de `tokens/talune.tokens.json`:

- Windows: `ResourceDictionary` XAML.
- Apple: Swift `Color`/`Font` extensions.
- Android: Compose theme.
- Web/Svelte (Talune): `tokens.css` + `fonts.css` de `generated/`, via
  `client/scripts/sync-tokens.mjs` no talune-app (cópia vendorizada, não
  dependência).

Nenhum app declara cor literal.

## Documentação

- [Arquitetura](docs/architecture.md)
- [Rota](docs/route.md)
- [Status](docs/status.md)
- [Roadmap](docs/roadmap.md)
- [Tokens](docs/tokens.md)
- [Cor](docs/color.md)
- [Tipografia](docs/typography.md)
- [Movimento](docs/motion.md)
- [Acessibilidade](docs/accessibility.md)
- [UI/UX](docs/specs/ui-ux.md)
- [Referência visual](docs/specs/visual-reference.md)
- [Componentes](docs/specs/components.md)
- [ADR 0001](docs/adr/0001-tokens-source.md)

## Licença

Proprietária. Ver [LICENSE](LICENSE).
