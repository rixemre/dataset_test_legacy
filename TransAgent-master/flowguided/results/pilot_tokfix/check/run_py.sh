#!/bin/bash
# usage: run_py.sh <script.py> [args]  — runs a Python script in the TransAgent venv with Joern on PATH
cd ~/transagent && source venv/bin/activate && export PATH=$HOME/transagent/joern/joern-cli:$PATH
python "$@" 2>&1 | grep -v -e FutureWarning -e 'warn(' -e 'Creat floder'
