#!/usr/bin/env bash
cd "$(dirname "$0")/.."
export EXE=./Builds/RadarCrowdV7/RadarCrowd.exe
echo "sweep2 started $(date '+%F %T')" > Runs/sweep2.log
Tools/run_configs.sh Runs/sweep2 14 >> Runs/sweep2.log 2>&1
echo "sweep2 finished $(date '+%F %T')" >> Runs/sweep2.log
