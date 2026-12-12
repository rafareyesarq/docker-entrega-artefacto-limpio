from flask import Flask
import json

app = Flask(__name__)

@app.route("/")
def inicio():
    with open("resultado/info.json") as f:
        datos = json.load(f)
    return f"<h1>{datos['mensaje']}</h1><p>Generado el: {datos['generado']}</p>"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)