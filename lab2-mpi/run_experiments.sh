#!/bin/bash
# Usage: ./run_experiments.sh <exe> <numDP> <numCL> <repeats> <out.csv>
EXE=${1:-./flpenum_mpi}; DP=${2:-6500}; CL=${3:-61}; REP=${4:-3}; OUT=${5:-results.csv}
echo "procs,rep,matrix,search,total,solution" > "$OUT"
for np in 1 2 4 8; do
  for r in $(seq 1 $REP); do
    o=$(mpirun -np $np "$EXE" $DP $CL)
    m=$(echo "$o" | grep Matricos | awk '{print $NF}')
    s=$(echo "$o" | grep Sprendinio | awk '{print $NF}')
    a=$(echo "$o" | grep Algoritmo | awk '{print $NF}')
    x=$(echo "$o" | grep Geriausias | sed 's/.*: //')
    echo "$np,$r,$m,$s,$a,\"$x\"" | tee -a "$OUT"
  done
done
