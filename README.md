# Hold'em Poker Math Trainer

Procedurally generated practice for the cheatsheet PDF. Every question is
created in place from random pots, bet sizes, equity/fold-equity estimates,
boards and ranges — there is no fixed exercise list. Topics: betting, facing
a bet, quick formulas, board anatomy, auto-profit spots, and MDA micros
(<25NL). Each question shows a 6-max table (UTG/HJ/CO/BTN/SB/BB) with the
hero and villain seats highlighted. Progress is stored only in your
browser's local storage.

No backend, no dependencies, no build step: `index.html`, `styles.css`,
`app.js` (generator logic + UI in one file, so core logic can also be
unit-tested under Node via its `module.exports`).

## Run locally

Option A — just open it:

```
open training-app/index.html   # macOS; or double-click the file
```

Option B — any static server (recommended, keeps localStorage reliable):

```bash
cd training-app
python3 -m http.server 8000
# then visit http://localhost:8000
```

## Deploy free (personal use)

- **Netlify Drop:** go to app.netlify.com/drop and drag the `training-app`
  folder onto the page. Done.
- **GitHub Pages (this project):** the repo
  `RichardOsz/poker-cheatsheet` is public with Pages served from the
  `gh-pages` branch (contents of this folder). After editing files here,
  update the site with:
  `git subtree push --prefix=training-app origin gh-pages`
- **Vercel / Cloudflare Pages:** import the repo, set the output/root
  directory to `training-app`, framework preset "Other" (no build command).

## Test the generators (optional)

```bash
node -e "const T=require('./app.js'); for(let i=0;i<5;i++) console.log(T.createQuestion({topics:['betting','facing','board','autoprofit','mda','breakeven'],difficulty:1}))"
```
