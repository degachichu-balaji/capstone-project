# NetPulse API

An in-memory FastAPI device API organized into routes, services, repositories, and domain events.

Install dependencies and start the development server:

```powershell
python -m pip install -r requirements.txt
uvicorn app.main:app --reload
```

The API documentation is available at `http://127.0.0.1:8000/docs`.

Run the tests with `pytest`.