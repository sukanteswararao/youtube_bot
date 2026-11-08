@echo off
cd /d "C:\Users\sumat\Documents\youtube_bot"
call venv\Scripts\activate
python generate_and_upload_viral_short.py >> automation_log.txt 2>&1