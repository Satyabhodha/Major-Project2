from flask import Blueprint, render_template
import pandas as pd
import os

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/")
def home():
    return render_template("index.html")


@dashboard_bp.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")


@dashboard_bp.route("/heatmap_view")
def heatmap_view():
    return render_template("heatmap.html")


@dashboard_bp.route("/safe_route_map")
def safe_route_map():
    return render_template("safe_route_map.html")


@dashboard_bp.route("/history")
def history():
    records = []

    if os.path.exists("evacuation_history.csv"):
        df = pd.read_csv("evacuation_history.csv")
        records = df.to_dict(orient="records")

    return render_template("history.html", records=records)