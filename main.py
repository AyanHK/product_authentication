"""
Kashmir Authenticity Portal - Main Flask Application
Entry point for Vercel deployment.
"""

import os
from flask import Flask, render_template, jsonify, request, redirect, url_for
from flask_cors import CORS
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__, template_folder="templates", static_folder="static")
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")

# Enable CORS for API routes
CORS(app, resources={r"/api/*": {"origins": "*"}})

# ---------------------------------------------------------------------------
# Import API blueprints
# ---------------------------------------------------------------------------
from api.products import products_bp
from api.register import register_bp
from api.verify import verify_bp

app.register_blueprint(products_bp, url_prefix="/api")
app.register_blueprint(register_bp, url_prefix="/api")
app.register_blueprint(verify_bp, url_prefix="/api")

# ---------------------------------------------------------------------------
# Frontend routes
# ---------------------------------------------------------------------------

@app.route("/")
def index():
    """Serve the main landing page."""
    return render_template("index.html")


@app.route("/register")
def register_page():
    """Serve the manufacturer registration page."""
    return render_template("register.html")


@app.route("/verify")
def verify_page():
    """Serve the product verification page."""
    return render_template("verify.html")


@app.route("/products")
def products_page():
    """Serve the products listing page."""
    return render_template("products.html")


# ---------------------------------------------------------------------------
# Health check
# ---------------------------------------------------------------------------

@app.route("/health")
def health():
    return jsonify({"status": "ok", "service": "Kashmir Authenticity Portal"}), 200


# ---------------------------------------------------------------------------
# 404 handler
# ---------------------------------------------------------------------------

@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "Route not found"}), 404


@app.errorhandler(500)
def server_error(e):
    return jsonify({"error": "Internal server error"}), 500


# ---------------------------------------------------------------------------
# Vercel / local entry point
# ---------------------------------------------------------------------------

# Vercel expects a WSGI-compatible object named `app`
# (already defined above as the Flask instance)

if __name__ == "__main__":
    debug = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=debug, host="0.0.0.0", port=port)
