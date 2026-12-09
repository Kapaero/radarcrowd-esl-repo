#!/usr/bin/env bash
cd "$(dirname "$0")/.."
export EXE=./Builds/RadarCrowdV7/RadarCrowd.exe
echo "sweep3 started $(date '+%F %T')" > Runs/sweep3.log
Tools/run_configs.sh Runs/sweep3 14 >> Runs/sweep3.log 2>&1
echo "sweep3 finished $(date '+%F %T')" >> Runs/sweep3.log
