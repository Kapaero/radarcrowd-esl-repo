#!/usr/bin/env bash
cd "$(dirname "$0")/.."
export EXE=./Builds/RadarCrowdV7/RadarCrowd.exe
echo "sweep started $(date '+%F %T')" > Runs/sweep.log
Tools/run_configs.sh Runs/sweep 14 >> Runs/sweep.log 2>&1
echo "sweep finished $(date '+%F %T')" >> Runs/sweep.log
