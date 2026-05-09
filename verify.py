"""
api/verify.py
-------------
Product authenticity verification endpoint.

Routes:
  GET  /api/verify?code=<auth_code>   – verify a product by its auth code
  POST /api/verify                    – same, but code in JSON body
"""

from flask import Blueprint, jsonify, request
from utils.database import get_product_by_code, log_verification

verify_bp = Blueprint("verify", __name__)


def _do_verify(auth_code: str, ip: str | None = None):
    """Core verification logic shared by GET and POST handlers."""
    if not auth_code or not auth_code.strip():
        return jsonify({"success": False, "error": "auth_code is required."}), 400

    auth_code = auth_code.strip().upper()

    product = get_product_by_code(auth_code)

    if not product:
        return jsonify({
            "success": False,
            "authentic": False,
            "message": (
                "This code was not found in our database. "
                "This product may be counterfeit or the code is incorrect."
            ),
        }), 404

    if not product.get("is_verified"):
        return jsonify({
            "success": True,
            "authentic": False,
            "message": "This product has not yet been verified by our team.",
            "product": {
                "name": product.get("name"),
                "category": product.get("category"),
            },
        }), 200

    # Log the scan
    try:
        log_verification(product["id"], ip_address=ip)
    except Exception:
        pass  # Non-critical; don't fail the response over a log failure

    return jsonify({
        "success": True,
        "authentic": True,
        "message": "This product is authentic and verified by Kashmir Authenticity Portal.",
        "product": {
            "id": product.get("id"),
            "name": product.get("name"),
            "category": product.get("category"),
            "origin": product.get("origin"),
            "materials": product.get("materials"),
            "manufacturer_id": product.get("manufacturer_id"),
            "auth_code": product.get("auth_code"),
            "image_url": product.get("image_url"),
        },
    }), 200


@verify_bp.route("/verify", methods=["GET"])
def verify_get():
    """Verify a product by passing ?code= as a query parameter."""
    code = request.args.get("code", "")
    ip = request.headers.get("X-Forwarded-For", request.remote_addr)
    return _do_verify(code, ip=ip)


@verify_bp.route("/verify", methods=["POST"])
def verify_post():
    """Verify a product by posting JSON { \"code\": \"<auth_code>\" }."""
    data = request.get_json(force=True, silent=True) or {}
    code = data.get("code", "")
    ip = request.headers.get("X-Forwarded-For", request.remote_addr)
    return _do_verify(code, ip=ip)
