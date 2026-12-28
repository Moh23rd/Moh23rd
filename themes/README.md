# Profile themes

The root `README.md` and `CREDITS.md` hold the active theme. Both themes keep their own copy here, together with their assets, so you can switch at any time.

## Chainsaw Man (active)

- Root files: `README.md`, `CREDITS.md` (copies are in `themes/chainsaw-man/`).
- Assets stay at their original paths: `assets/intro-*`, `assets/quote-*`, `assets/footer-*`, `assets/headings/`, `assets/official/`, `assets/cards/`, `assets/stats/`, `assets/divider.svg`, and `output/snake-{dark,light}.svg` on the `output` branch.
- Palette: red, black, cream and white. Fonts: Share Tech Mono, EB Garamond and Orbitron.

## Frieren: Beyond Journey's End (saved)

- Saved files: `themes/frieren/README.md` and `themes/frieren/CREDITS.md`.
- Assets stay untouched under `assets/frieren/` plus `output/snake-frieren-{dark,light}.svg` on the `output` branch.
- Palette: moonlit navy, gold, azure, rose, mint, violet and amber. All generated graphics use flat solid colours, one colour per text, with no gradients. Fonts: Cinzel and EB Garamond.
- To switch to Frieren, replace the root files with the saved ones:

```sh
cp themes/frieren/README.md README.md
cp themes/frieren/CREDITS.md CREDITS.md
```

To return to Chainsaw Man later:

```sh
cp themes/chainsaw-man/README.md README.md
cp themes/chainsaw-man/CREDITS.md CREDITS.md
```

## Scheduled jobs

- `.github/workflows/stats-cards.yml` refreshes both card sets (`assets/cards/` and `assets/frieren/cards/`).
- `.github/workflows/stats.yml` rebuilds both language card sets (`assets/stats/` and `assets/frieren/stats/`).
- `.github/workflows/snake.yml` builds both snakes (`snake-{dark,light}.svg` and `snake-frieren-{dark,light}.svg`).
- `.github/workflows/footer-gif.yml` rebuilds the narrow footer GIFs for both themes.
- The Frieren fonts and official media can be rebuilt with `scripts/make-frieren-flowers.py`, `scripts/make-frieren-headings-svg.py`, `scripts/make-frieren-divider.py`, `scripts/make-frieren-intro-svg.py`, `scripts/make-frieren-quote-svg.py`, `scripts/make-frieren-footer-svg.py`, `scripts/make-frieren-footer-gif.mjs` and `scripts/make-frieren-media.py`.
