#!/bin/bash
cd ~/Desktop/Projects/job-monitor
source venv/bin/activate
python main.py >> cron.log 2>&1
