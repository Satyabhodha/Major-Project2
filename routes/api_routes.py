from flask import Blueprint, jsonify, request, render_template
from models.ai_model import detect_disaster_with_confidence
from models.risk_model import predict_risk

import os
import random
import pandas as pd
import folium
import math
import smtplib

from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

api_bp = Blueprint("api", __name__)

IMAGE_FOLDER = "static/images"

# =====================================
# GLOBAL STATE
# =====================================
current_disaster = {
    "lat": 12.9716,
    "lng": 77.5946
}

current_routes = []

current_prediction = {
    "type": "",
    "confidence": 0,
    "severity": 0
}

# =====================================
# SAFE SHELTERS
# =====================================
SAFE_SHELTERS = [

    {"name": "Shelter A", "lat": 12.9810, "lng": 77.6000},

    {"name": "Shelter B", "lat": 12.9650, "lng": 77.5800},

    {"name": "Shelter C", "lat": 12.9900, "lng": 77.6200},

    {"name": "Shelter D", "lat": 12.9500, "lng": 77.6100},

    {"name": "Shelter E", "lat": 12.9780, "lng": 77.5600},
]

# =====================================
# EMERGENCY CONTACTS
# =====================================
EMERGENCY_CONTACTS = {

    "Fire": {
        "department": "Fire Brigade",
        "email": "Firedepartmentdpt@gmail.com"
    },

    "Flood": {
        "department": "Flood Control Room",
        "email": "Floodcontroldpt@gmail.com"
    },

    "Earthquake / Structural Damage": {
        "department": "Disaster Response Force",
        "email": "Earthquakehelpdpt@gmail.com"
    },

    "Landslide": {
        "department": "Geological Rescue Team",
        "email": "Landsliderescue@gmail.com"
    }
}

# =====================================
# EMAIL CONFIG
# =====================================
EMAIL_ADDRESS = "santoshkulkarni067@gmail.com"

EMAIL_PASSWORD = "htmeluelhufbcezr"

# =====================================
# DISTANCE CALCULATOR
# =====================================
def calculate_distance(lat1, lon1, lat2, lon2):

    R = 6371

    dlat = math.radians(lat2 - lat1)

    dlon = math.radians(lon2 - lon1)

    a = (
        math.sin(dlat / 2) ** 2 +

        math.cos(math.radians(lat1)) *

        math.cos(math.radians(lat2)) *

        math.sin(dlon / 2) ** 2
    )

    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return round(R * c, 2)

# =====================================
# GET DISASTER IMAGE + PREDICTION
# =====================================
@api_bp.route("/get_image")
def get_image():

    try:

        images = [

            img for img in os.listdir(IMAGE_FOLDER)

            if img.lower().endswith(".jpg")
        ]

        if not images:

            return jsonify({

                "image": "",

                "type": "No Images Found",

                "confidence": 0,

                "severity": 0
            })

        selected = random.choice(images)

        image_path = os.path.join(
            IMAGE_FOLDER,
            selected
        )

        prediction = detect_disaster_with_confidence(
            image_path
        )

        current_prediction["type"] = prediction["type"]

        current_prediction["confidence"] = prediction["confidence"]

        current_prediction["severity"] = prediction["severity"]

        current_disaster["lat"] = (
            12.9716 + random.uniform(-0.02, 0.02)
        )

        current_disaster["lng"] = (
            77.5946 + random.uniform(-0.02, 0.02)
        )

        return jsonify({

            "image": "/" + image_path.replace("\\", "/"),

            "type": prediction["type"],

            "confidence": prediction["confidence"],

            "severity": prediction["severity"]
        })

    except Exception as e:

        print("GET_IMAGE ERROR:", str(e))

        return jsonify({

            "image": "",

            "type": "Error",

            "confidence": 0,

            "severity": 0
        })

# =====================================
# GENERATE MULTIPLE SAFE ROUTES
# =====================================
@api_bp.route("/safe_route")
def safe_route():

    global current_routes

    selected_shelters = random.sample(

        SAFE_SHELTERS,

        min(3, len(SAFE_SHELTERS))
    )

    routes = []

    for shelter in selected_shelters:

        distance = calculate_distance(

            current_disaster["lat"],

            current_disaster["lng"],

            shelter["lat"],

            shelter["lng"]
        )

        eta = round((distance / 30) * 60)

        routes.append({

            "name": shelter["name"],

            "lat": shelter["lat"],

            "lng": shelter["lng"],

            "distance": distance,

            "eta": eta
        })

    current_routes = routes

    return jsonify({
        "routes": routes
    })

# =====================================
# SAFE ROUTE MAP PAGE
# =====================================
@api_bp.route("/safe_route_map")
def safe_route_map():

    return render_template(

        "safe_route_map.html",

        disaster_lat=current_disaster["lat"],

        disaster_lng=current_disaster["lng"],

        routes=current_routes
    )

# =====================================
# SEND EMERGENCY EMAIL ALERT
# =====================================
@api_bp.route("/send_alert", methods=["POST"])
def send_alert():

    data = request.get_json()

    disaster_type = data.get("disaster_type")

    severity = data.get("severity")

    if disaster_type not in EMERGENCY_CONTACTS:

        return jsonify({
            "message": "No alert needed"
        })

    contact = EMERGENCY_CONTACTS[disaster_type]

    alert_message = (

        f"🚨 EMERGENCY ALERT 🚨\n\n"

        f"Disaster Type : {disaster_type}\n\n"

        f"Severity Level : {severity}/10\n\n"

        f"Disaster Location:\n"

        f"Latitude  : {round(current_disaster['lat'], 4)}\n"

        f"Longitude : {round(current_disaster['lng'], 4)}\n\n"

        f"Nearest Safe Shelters:\n"
    )

    # =====================================
    # ADD ROUTE DETAILS
    # =====================================

    for route in current_routes:
        alert_message += (

            f"\n• {route['name']}"

            f" | Distance: {route['distance']} km"

            f" | ETA: {route['eta']} mins"
        )

    alert_message += (

        "\n\nImmediate emergency response required."

        "\n\nAI Disaster Monitoring System"
    )

    try:

        msg = MIMEMultipart()

        msg["From"] = EMAIL_ADDRESS

        msg["To"] = contact["email"]

        msg["Subject"] = (
            f"Emergency Alert - {disaster_type}"
        )

        msg.attach(
            MIMEText(alert_message, "plain")
        )

        server = smtplib.SMTP(
            "smtp.gmail.com",
            587
        )

        server.starttls()

        server.login(
            EMAIL_ADDRESS,
            EMAIL_PASSWORD
        )

        server.send_message(msg)

        server.quit()

        print("\n====================")
        print("EMAIL ALERT SENT")
        print("Department:", contact["department"])
        print("Email:", contact["email"])
        print(alert_message)
        print("====================\n")

    except Exception as e:

        print("EMAIL ERROR:", str(e))

    return jsonify({

        "department": contact["department"],

        "email": contact["email"],

        "message": alert_message
    })

# =====================================
# COMPLETE EVACUATION
# =====================================
@api_bp.route("/complete_evacuation", methods=["POST"])
def complete_evacuation():

    data = request.get_json()

    disaster_type = data.get("disaster_type")

    victims = data.get("victims")

    rescued = data.get("rescued")

    final_severity = data.get("final_severity")

    file_exists = os.path.exists(
        "evacuation_history.csv"
    )

    df = pd.DataFrame([{

        "Disaster Type": disaster_type,

        "Victims": victims,

        "Rescued": rescued,

        "Final Severity": final_severity
    }])

    df.to_csv(

        "evacuation_history.csv",

        mode="a",

        header=not file_exists,

        index=False
    )

    return jsonify({
        "message": "Evacuation data saved successfully."
    })

# =====================================
# HEATMAP
# =====================================
@api_bp.route("/heatmap")
def heatmap():

    disaster_map = folium.Map(

        location=[12.9716, 77.5946],

        zoom_start=12
    )

    if os.path.exists("prediction_history.csv"):

        df = pd.read_csv(
            "prediction_history.csv"
        )

        for _, row in df.tail(30).iterrows():

            severity = float(row["Severity"])

            lat = (
                12.9716 + random.uniform(-0.03, 0.03)
            )

            lon = (
                77.5946 + random.uniform(-0.03, 0.03)
            )

            if severity >= 8:

                color = "red"

            elif severity >= 5:

                color = "orange"

            else:

                color = "green"

            folium.CircleMarker(

                location=[lat, lon],

                radius=10,

                popup=(
                    f"{row['Disaster Type']} "
                    f"| Severity {severity}"
                ),

                color=color,

                fill=True,

                fill_color=color

            ).add_to(disaster_map)

    disaster_map.save(
        "templates/heatmap.html"
    )

    return jsonify({
        "message": "Heatmap Generated"
    })

# =====================================
# RISK PREDICTION
# =====================================
@api_bp.route("/predict_risk", methods=["POST"])
def predict_risk_route():

    try:

        severity = int(request.form["severity"])

        victims = int(request.form["victims"])

        rescued = int(request.form["rescued"])

        risk = predict_risk(
            severity,
            victims,
            rescued
        )

        return render_template(

            "result.html",

            risk=round(float(risk), 2)
        )

    except Exception as e:

        return (
            f"Risk Prediction Error: {str(e)}"
        )