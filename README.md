# Spelman Sisterhood Network

Senior Design project. The project connects Spelman students with alumnae for short career conversations. This demonstration uses fictional profiles and questions only. Visitors register a fictional username and a unique demo password, then log in. Passwords are stored as hashes and each demo account has a separate sample database. This is not school identity verification. Do not use real names, email addresses or existing passwords.

## Run locally

1. Create and activate a Python virtual environment.
2. Run `pip install -r requirements.txt`.
3. Run `python app.py`.
4. Open http://localhost:5000.

Register or log in with a demo account. Choose Continue as an alumna, add Kayla Whitfield's fictional profile and open a sample time. Switch role to the student, browse Discover Alumnae, choose Ask for 15 minutes and send a sample question. Switch back to the alumna desk and lock the time. The booked time disappears from the directory and My Pipeline shows the result. Click Fresh demo to restart the walkthrough without signing out. Log out to end the session. The sample database and demo accounts are temporary and not intended for production use.

## Tests

Run `python -m unittest -v`. Seven tests cover the directory, invalid input, profile creation and availability, duplicate booking prevention, separate visitor demo sessions, restored profiles and images, and account registration, login, logout and isolation.

## Deploy a demo

Use a Python web service with build command `pip install -r requirements.txt` and start command `gunicorn --workers 1 --bind 0.0.0.0:$PORT wsgi:app`. The WSGI application enables the fictional demo mode and requires authentication for booking APIs. Set a unique `SECRET_KEY` environment variable for deployment. The free Render host may clear the SQLite account and sample booking files on restart or redeployment.

## Next steps

The demo uses the original design's colors, typography, imagery, role navigation and fictional names, connected to Flask. Campus photographs are decorative and do not depict the sample profiles. Add school identity verification, real role checks, persistent PostgreSQL storage and tests for concurrent bookings before allowing real students or alumnae to use the app. The prep studio, resume notes and referrals are planned features. No real student data is intended for this demonstration.
