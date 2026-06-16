
@echo off
cd /d "c:\laragon\www\fbr-invoice-uploader"
call venv\Scripts\activate.bat
python test_db_init.py
pause
