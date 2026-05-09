"""
api/register.py
---------------
Manufacturer registration endpoint.

Routes:
  POST /api/register   – register a new manufacturer account
  GET  /api/register   – check registration status by email (query param)
"""

from flask import Blueprint, jsonify, request
from utils.database import (
    get_manufacturer_by_email,
    insert_manufacturer,
)
from utils.manufacturer_tool import (
    validate_registration_payload,
    hash_password,
    generate_manufacturer_id,
    sanitize_string,
    current_utc_iso,
)

register_bp = Blueprint("register", __name__)


@register_bp.route("/register", methods=["POST"])
def register_manufacturer():
    """
    Register a new manufacturer.
    Expects JSON: name, email, phone, business_name, address, password.
    Optional: website, description.
    """
    try:
        data = request.get_json(force=True, silent=True) or {}

        # Validate
        errors = validate_registration_payload(data)
        if errors:
            return jsonify({"success": False, "errors": errors}), 400

        email = data["email"].strip().lower()

        # Prevent duplicate registrations
        existing = get_manufacturer_by_email(email)
        if existing:
            return jsonify({
                "success": False,
                "error": "An account with this email address already exists.",
            }), 409

        # Build manufacturer record
        manufacturer_record = {
            "id": generate_manufacturer_id(),
            "name": sanitize_string(data["name"]),
            "email": email,
            "phone": sanitize_string(data["phone"]),
            "business_name": sanitize_string(data["business_name"]),
            "address": sanitize_string(data["address"], max_length=500),
            "website": sanitize_string(data.get("website", "")),
            "description": sanitize_string(data.get("description", ""), max_length=1000),
            "password_hash": hash_password(data["password"]),
            "is_approved": False,   # admin approval required
            "created_at": current_utc_iso(),
        }

        created = insert_manufacturer(manufacturer_record)

        # Don't return the password hash to the client
        created.pop("password_hash", None)

        return jsonify({
            "success": True,
            "message": (
                "Registration submitted. Your account is pending admin approval. "
                "You will receive an email once approved."
            ),
            "manufacturer": created,
        }), 201

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@register_bp.route("/register", methods=["GET"])
def check_registration():
    """Check whether an email address is already registered."""
    email = request.args.get("email", "").strip().lower()
    if not email:
        return jsonify({"success": False, "error": "email query parameter required."}), 400

    try:
        existing = get_manufacturer_by_email(email)
        return jsonify({
            "success": True,
            "registered": existing is not None,
        }), 200

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500
