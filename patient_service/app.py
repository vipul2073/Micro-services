from flask import Flask, request, jsonify
import json
import os
from flask_cors import CORS

app = Flask(__name__)
DATA_FILE = "patients.json"
CORS(app)

# def data_load():
#     if not os.path.exists(DATA_FILE):
#         return []
#     with open(DATA_FILE, "r") as f:
#         try:
#             return json.load(f)
#         except:
#             return []
# 
def data_load():
    if not os.path.exists(DATA_FILE):
        return []

    try:
        with open(DATA_FILE, "r") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except:
        return []


def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

@app.route("/patients", methods=["POST"])
def add_patient():
    data = data_load()

    new_patient = request.get_json()
    if not new_patient:
        return jsonify({"error": "JSON body required"}), 400

    new_id = 1 if len(data) == 0 else data[-1]["id"] + 1
    new_patient["id"] = new_id

    data.append(new_patient)
    save_data(data)

    return jsonify(new_patient), 201


@app.route("/patients/<int:patient_id>", methods=["GET"])
def get_patient(patient_id):
    data = data_load()

    for x in data:
        if x["id"] == patient_id:
            return jsonify(x), 200

    return jsonify({"error": "Patient Not Found"}), 404

@app.route("/patient", methods=["GET"])
def get_all_patients():
    data = data_load()
    return jsonify(data), 200



if __name__ == "__main__":
    app.run(port=5001)
