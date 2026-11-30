# Spelman Sisterhood Network

Senior Design proposal proof of work. The project connects students with alumnae for short career conversations. This local demo uses fictional profiles and does not verify identities or collect real student information. The finished app will implement authenticated student and alumna accounts.

## Run locally

1. Create and activate a Python virtual environment.
2. Run `pip install -r requirements.txt`.
3. Run `python app.py`.
4. Open http://localhost:5000.

Choose an alumna, send a question and accept the request. The demo database persists locally.

## Tests

Run `python -m unittest -v`. Tests check that the directory loads, invalid input is rejected and only one request can be accepted for an available time.

## Next steps

Connect the previously designed React interface to the backend. Add real accounts, role checks and PostgreSQL storage before any public deployment. No real user data is included in this demonstration.
