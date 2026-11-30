# Spelman Sisterhood Network

Senior Design project. The project connects Spelman students with alumnae for short career conversations. This demonstration uses fictional profiles and questions only. It does not verify identities or collect real student information. Each browser session has its own sample database.

## Run locally

1. Create and activate a Python virtual environment.
2. Run `pip install -r requirements.txt`.
3. Run `python app.py`.
4. Open http://localhost:5000.

Add Sample Alumna C, select her profile and open a sample time. Choose the new time in Discover Alumnae, send a sample question and accept the request. The booked time disappears from the directory. Click Start a fresh demo to restart the walkthrough. The sample database is temporary and not intended for production use.

## Tests

Run `python -m unittest -v`. Five tests cover the directory, invalid input, profile creation and availability, duplicate booking prevention and separate visitor demo sessions.

## Deploy a demo

Use a Python web service with build command `pip install -r requirements.txt` and start command `gunicorn --workers 1 --bind 0.0.0.0:$PORT wsgi:app`. The WSGI application enables the fictional demo mode. Set a unique `SECRET_KEY` environment variable for deployment. The sample SQLite files on the host may be cleared on restart.

## Next steps

Connect the previously designed React interface to the backend. Add real accounts, role checks, PostgreSQL storage and tests for concurrent bookings before allowing real students or alumnae to use the app. No real user data is included in this demonstration.
