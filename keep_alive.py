import os
from flask import Flask
from threading import Thread

app = Flask(__name__)


@app.route("/")
def index():
    return "Alive"


def run():
    # Render/Koyeb/Railway kasih port lewat env PORT; default 8080
    port = int(os.getenv("PORT", 8080))
    app.run(host="0.0.0.0", port=port)


def keep_alive():
    t = Thread(target=run, daemon=True)
    t.start()
