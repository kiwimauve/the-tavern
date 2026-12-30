# Atelier de The Tavern (pour le développement, rien ici n'est utilisé par le site)

- `gt/` : source de la Game Table (`head.html`, `app1.js` à `app11.js`, `art.json`). `build.py` l'assemble dans `tools/game-table/index.html`, qu'il ne faut pas modifier à la main. La fiche et le tracker se modifient directement.
- `test/` : tests (Playwright, Chrome, faux Firebase `fakefire.js` qui applique les vraies règles).
  - `bash dev/test/setup.sh <code>` : installe l'atelier dans `/home/claude/test` et `/home/claude/gt`.
  - `python3 run.py` : seulement les outils modifiés, pendant le travail. `python3 run.py all` : tout, une fois avant de publier (environ 8 minutes).
  - `edit.py` : remplacements exacts et changement de version partout.
  - `bash save.sh` : recopie l'atelier ici avant de publier.
