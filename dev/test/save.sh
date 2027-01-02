#!/bin/bash
# copie l'atelier (tests + source de la Game Table) dans dev/ du depot, sans le code de table. A lancer avant de publier.
set -e; D=/home/claude/the-tavern/dev; mkdir -p $D/test/assets $D/gt
cd /home/claude/test; for t in $(python3 -c "import run;print(' '.join(t for v in run.G.values() for t in v if t!='book'))") run edit lockclass; do [ -f $t.py ] && cp $t.py $D/test/; done
cp fakefire.js save.sh setup.sh $D/test/; mkdir -p $D/test/compat; cp compat/sitecustomize.py $D/test/compat/; cp durees.json $D/test/ 2>/dev/null || true; for a in "cave 24x16.png" tr.json village_1.jpg grotte_none.jpg foret_2.jpg plaine_1.jpg; do cp "assets/$a" $D/test/assets/; done
cp ../gt/app*.js ../gt/head.html ../gt/art.json ../gt/build.py $D/gt/
C=$(cat /home/claude/test/.code); sed -i "s/$C/@@TABLECODE@@/g" $D/test/*.py; ! grep -rlF "$C" $D
