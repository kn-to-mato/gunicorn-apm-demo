from flask import Flask

app = Flask(__name__)


@app.get("/")
def index():
    return "ok"


# gunicorn import target: makepla_storedev.wsgi:application
application = app


