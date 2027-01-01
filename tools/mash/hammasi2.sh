# hammasi2.sh <mashina> [1: tayyor+yengil ham]
cd ish/work/mash; export PYTHONPATH=tools/mash; P=../../venv/bin/python; T=tools/mash
{ [ "$2" = 1 ] && $P $T/tayyor.py $1 && $P $T/yengil.py $1; [ "$2" = 1 -o "$2" = 2 ] && case $1 in mistral|amg|ghost|brabus|mie|genesis) $P $T/salon8.py $1;; *) $P $T/salon.py $1;; esac; $P $T/qadoq.py $1; } > hm_$1.log 2>&1; echo $1 $?; grep -h "teskari\|ichkariga\|Error\|astar\|MB {" hm_$1.log | cut -c1-260
