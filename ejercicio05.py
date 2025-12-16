from flask import Flask, jsonify

app = Flask(__name__)

@app.route("/")
def inicio():
    return "<h1>Hola desde HTML</h1>"

@app.route("/saludo")
def saludo():
    return jsonify({"msg": "Hola"})

app.run(debug=True)
