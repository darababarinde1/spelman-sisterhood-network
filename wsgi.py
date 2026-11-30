from app import create_app

app = create_app(public_demo=True,require_auth=True)
