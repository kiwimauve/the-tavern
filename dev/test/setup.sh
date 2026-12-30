#!/bin/bash
# remet l'atelier en place dans une nouvelle session : bash /home/claude/the-tavern/dev/test/setup.sh <code de table de depart, voir les notes du projet>
set -e; [ -n "$1" ] || { echo "donner le code de table"; exit 1; }
S=$(cd "$(dirname "$0")/.." && pwd); H=${2:-/home/claude}; mkdir -p $H/test $H/gt; cp -r $S/test/. $H/test/; cp -r $S/gt/. $H/gt/; echo "$1" > $H/test/.code; sed -i "s/@@TABLECODE@@/$1/g" $H/test/*.py
python3 -c "import playwright" 2>/dev/null || pip install --break-system-packages -q playwright; which google-chrome node >/dev/null && echo "pret : cd $H/test && python3 run.py"
