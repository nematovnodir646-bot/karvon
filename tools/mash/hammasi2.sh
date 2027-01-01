# hammasi2.sh <mashina> [1: hamma bosqich, 2: salondan boshlab]. Repo ildizidan ishga tushiriladi
mkdir -p ish/work/mash; export PYTHONPATH=tools/mash; P=${PYTHON:-python3}; T=tools/mash; L=ish/work/mash/hm_$1.log
{ [ "$2" = 1 ] && $P $T/tayyor.py $1 && $P $T/yengil.py $1; [ "$2" = 1 -o "$2" = 2 ] && case $1 in mistral|amg|ghost|brabus|mie|genesis) $P $T/salon8.py $1;; *) $P $T/salon.py $1;; esac; $P $T/qadoq.py $1; } > $L 2>&1; echo $1 $?; grep -h "teskari\|ichkariga\|Error\|astar\|MB {" $L | cut -c1-260
