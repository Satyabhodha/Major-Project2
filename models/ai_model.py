import tensorflow as tf
import numpy as np
from PIL import Image
import csv
import os
import random
from datetime import datetime

# -----------------------------
# CLASS LABELS
# -----------------------------
CLASS_NAMES = [
    "Earthquake / Structural Damage",
    "Fire",
    "Flood",
    "Landslide",
    "No Disaster"
]

# -----------------------------
# CONFIG
# -----------------------------
CONFIDENCE_THRESHOLD = 0.45
NO_DISASTER_MIN_CONFIDENCE = 0.75

# -----------------------------
# LOAD MODEL
# -----------------------------
model = tf.keras.models.load_model(
    "models/disaster_model.h5",
    custom_objects={
        "preprocess_input": tf.keras.applications.mobilenet_v2.preprocess_input
    }
)

# -----------------------------
# SEVERITY CALCULATION
# -----------------------------
def calculate_severity(confidence):
    if confidence >= 0.95:
        return 10
    elif confidence >= 0.90:
        return 9
    elif confidence >= 0.85:
        return 8
    elif confidence >= 0.80:
        return 7
    elif confidence >= 0.75:
        return 6
    elif confidence >= 0.70:
        return 5
    else:
        return 4

# -----------------------------
# LOGGING
# -----------------------------
def log_prediction(image_path, disaster_type, confidence, severity):
    file_exists = os.path.isfile("prediction_history.csv")

    with open("prediction_history.csv", "a", newline="") as file:
        writer = csv.writer(file)

        if not file_exists:
            writer.writerow([
                "Timestamp",
                "Image",
                "Disaster Type",
                "Confidence",
                "Severity"
            ])

        writer.writerow([
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            image_path,
            disaster_type,
            round(confidence, 4),
            severity
        ])

# -----------------------------
# MAIN PREDICTION FUNCTION
# -----------------------------
def detect_disaster_with_confidence(img_path):
    img = Image.open(img_path).convert("RGB")
    img = img.resize((224, 224))

    img_array = np.array(img)
    img_array = np.expand_dims(img_array, axis=0)

    prediction = model.predict(img_array, verbose=0)[0]

    print("\nPrediction Scores:")
    for i, score in enumerate(prediction):
        print(f"{CLASS_NAMES[i]} : {round(float(score), 4)}")

    predicted_index = np.argmax(prediction)
    predicted_class = CLASS_NAMES[predicted_index]
    confidence = float(prediction[predicted_index])

    # -----------------------------
    # LOGIC RULES
    # -----------------------------

    # No Disaster should always have low severity
    if predicted_class == "No Disaster":

        if confidence < NO_DISASTER_MIN_CONFIDENCE:
            disaster_type = "Uncertain / Needs Review"
            severity = 1
        else:
            disaster_type = "No Disaster"
            severity = random.randint(0, 2)

    # Low confidence disaster prediction
    elif confidence < CONFIDENCE_THRESHOLD:
        disaster_type = "Uncertain / Needs Review"
        severity = 0

    else:
        disaster_type = predicted_class
        severity = calculate_severity(confidence)

    log_prediction(img_path, disaster_type, confidence, severity)

    return {
        "type": disaster_type,
        "confidence": round(confidence * 100, 2),
        "severity": severity
    }