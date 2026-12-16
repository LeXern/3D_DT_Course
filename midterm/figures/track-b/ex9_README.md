# Exercise 9 – Geographic digital twin from sensor data (Track B2)

Status (16 Dec 2026): done. `enschede-sensor-twin/` is the completed workshop project (FastAPI backend + HTML/CSS/JS + Leaflet) for RIVM Samen Meten box SMC_19460 (Thing 12324, temperature datastream 55965).

- Start: double-click `enschede-sensor-twin\start_twin.bat` (creates `.venv` the first time), then open http://127.0.0.1:8000/ ; API: http://127.0.0.1:8000/api/twin ; docs: http://127.0.0.1:8000/docs
- `pip_freeze.txt` – exact package versions used (fastapi 0.160.0, uvicorn 0.54.0, httpx 0.28.1)

Observation on 15 Dec: the newest reading of SMC_19460 was from 10 Dec 03:00 UTC (138 h old); the twin correctly reported "Old observation".
