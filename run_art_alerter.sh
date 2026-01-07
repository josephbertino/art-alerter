#!/bin/bash
# Simple wrapper script for art alerter execution
# Anacron handles the scheduling, so this just runs the script

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

cd "$SCRIPT_DIR"
./venv/bin/python3 ./art_alerter.py
