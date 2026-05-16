from flask import Flask
from routes.api_routes import api_bp
from routes.dashboard_routes import dashboard_bp

app = Flask(__name__)

app.register_blueprint(api_bp)
app.register_blueprint(dashboard_bp)

if __name__ == "__main__":
    app.run(debug=True)