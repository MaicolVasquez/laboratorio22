from flask import Flask, request, jsonify

app = Flask(__name__)

@app.route("/sumar", methods=["POST"])
def sumar():
    data = request.get_json()
    resultado = data["a"] + data["b"]
    return jsonify({"suma": resultado})

app.run(debug=True)
