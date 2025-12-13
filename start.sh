#!/bin/bash
cd /app/
python3 init_sys.py
python3 migrate_sqlite.py
python3 main.py -job True -init True