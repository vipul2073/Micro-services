from flask import Flask, request, jsonify
import os
import json
import urllib.request
from flask_cors import CORS

app = Flask(__name__)
DATA_FILE = "appointment.json"
PATIENT_SERVICE_URL = "http://127.0.0.1:5001/patients/"
CORS(app)

def load_data():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, 'r') as f:
        return json.load(f)

def save_data(data):
    with open(DATA_FILE, 'w') as f:
        json.dump(data, f, indent=4)

def patient_exists(patient_id):
    try:
        with urllib.request.urlopen(PATIENT_SERVICE_URL + str(patient_id)) as resp:
            return resp.status == 200 
    except:
        return False
    
@app.route("/appointments", methods = ["POST"])
def create_appointment():
    body = request.json
    patient_id = body.get("patient_id")

    if not patient_exists(patient_id):
        return jsonify({"error": "Invalid Patient_id"}), 400
    
    data = load_data()
    new_id = 1 if len(data) == 0 else data[-1]["id"] + 1
    body["id"] = new_id

    data.append(body)
    save_data(data)

    return jsonify(body), 201

# @app.route("/appointment/<int:appt_id>", methods=["GET"])
# def get_appointment(appt_id):
#     data = load_data()

#     for a in data :
#         if a["id"] == appt_id:
#             return jsonify(a), 200
#     return jsonify({"error": "Appointment Not Found"}), 404

@app.route("/appointment/<int:appt_id>", methods=["GET"])
def get_appointment(appt_id):
    data = load_data()

    # find appointment
    appointment = None
    for a in data:
        if a["id"] == appt_id:
            appointment = a
            break

    if appointment is None:
        return jsonify({"error": "Appointment Not Found"}), 404

    # fetch patient details from patient service
    try:
        with urllib.request.urlopen(PATIENT_SERVICE_URL + str(appointment["patient_id"])) as resp:
            patient_data = json.loads(resp.read().decode())
            appointment["patient_name"] = patient_data.get("name")   # NEW
    except:
        appointment["patient_name"] = "Unknown"   # fallback

    return jsonify(appointment), 200


@app.route("/appointment", methods=["GET"])
def get_all_appointments():
    data = load_data()
    return jsonify(data), 200

if __name__ == "__main__":
    app.run(port=5002)