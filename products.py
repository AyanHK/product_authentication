"""
api/products.py
---------------
Products API endpoints.

Routes:
  GET  /api/products          – list all verified products
  GET  /api/products/<id>     – get a single product by UUID
  POST /api/products          – submit a new product (manufacturer auth required)
"""

from flask import Blueprint, jsonify, request
from utils.database import get_all_products, get_product_by_id, insert_product
from utils.manufacturer_tool import (
    validate_product_payload,
    generate_auth_code,
    sanitize_string,
    current_utc_iso,
)

products_bp = Blueprint("products", __name__)


@products_bp.route("/products", methods=["GET"])
def list_products():
    """Return all verified products with optional pagination."""
    try:
        limit = min(int(request.args.get("limit", 50)), 200)
        offset = int(request.args.get("offset", 0))
        category = request.args.get("category", "").strip()

        products = get_all_products(limit=limit, offset=offset)

        if category:
            products = [p for p in products if p.get("category", "").lower() == category.lower()]

        return jsonify({
            "success": True,
            "count": len(products),
            "products": products,
        }), 200

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@products_bp.route("/products/<product_id>", methods=["GET"])
def get_product(product_id: str):
    """Return a single product by its UUID."""
    try:
        product = get_product_by_id(product_id)
        if not product:
            return jsonify({"success": False, "error": "Product not found."}), 404
        return jsonify({"success": True, "product": product}), 200

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@products_bp.route("/products", methods=["POST"])
def submit_product():
    """
    Submit a new product for listing.
    Expects JSON body with: name, category, description, manufacturer_id.
    Optionally: image_url, origin, materials.
    """
    try:
        data = request.get_json(force=True, silent=True) or {}

        # Validate payload
        errors = validate_product_payload(data)
        if errors:
            return jsonify({"success": False, "errors": errors}), 400

        # Build product record
        product_record = {
            "name": sanitize_string(data["name"]),
            "category": sanitize_string(data["category"]),
            "description": sanitize_string(data["description"], max_length=2000),
            "manufacturer_id": sanitize_string(data["manufacturer_id"]),
            "image_url": sanitize_string(data.get("image_url", "")),
            "origin": sanitize_string(data.get("origin", "Kashmir")),
            "materials": sanitize_string(data.get("materials", "")),
            "auth_code": generate_auth_code(),
            "is_verified": False,   # admin review required before listing
            "created_at": current_utc_iso(),
        }

        created = insert_product(product_record)
        return jsonify({
            "success": True,
            "message": "Product submitted for review.",
            "product": created,
        }), 201

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500
