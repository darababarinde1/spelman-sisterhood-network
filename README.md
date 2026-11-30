# Spelman Sisterhood Network

Senior Design project. The project connects Spelman students with alumnae for short career conversations. This demonstration uses fictional profiles and questions only. It does not verify identities or collect real student information. Each browser session has its own sample database.

## Run locally

1. Create and activate a Python virtual environment.
2. Run `pip install -r requirements.txt`.
3. Run `python app.py`.
4. Open http://localhost:5000.

Choose Continue as an alumna, add Kayla Whitfield's fictional profile and open a sample time. Switch role to the student, browse Discover Alumnae, choose Ask for 15 minutes and send a sample question. Switch back to the alumna desk and lock the time. The booked time disappears from the directory and My Pipeline shows the result. Click Fresh demo to restart the walkthrough. The sample database is temporary and not intended for production use.

## Tests

Run `python -m unittest -v`. Six tests cover the directory, invalid input, profile creation and availability, duplicate booking prevention, separate visitor demo sessions and the restored profiles and images.

## Deploy a demo

Use a Python web service with build command `pip install -r requirements.txt` and start command `gunicorn --workers 1 --bind 0.0.0.0:$PORT wsgi:app`. The WSGI application enables the fictional demo mode. Set a unique `SECRET_KEY` environment variable for deployment. The sample SQLite files on the host may be cleared on restart.

## Next steps

The demo uses the original design's colors, typography, imagery, role navigation and fictional names, connected to Flask. Campus photographs are decorative and do not depict the sample profiles. Add real accounts, role checks, PostgreSQL storage and tests for concurrent bookings before allowing real students or alumnae to use the app. The prep studio, resume notes and referrals are planned features. No real user data is included in this demonstration.
