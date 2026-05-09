"""
api/verify.py — Vercel serverless function
GET /api/verify?serial=KSH-2024-001
Returns product details if found, or {"found": false}.
"""

import sys
import os
import json

# Make sure database.py is importable from the project root
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import database as db


def handler(request, response):
    # Vercel passes query params via request.args (similar to Flask)
    serial = (request.args.get("serial") or "").strip().upper()

    if not serial:
        response.status_code = 400
        return response.json({"error": "serial parameter is required"})

    product = db.get_product(serial)

    if product:
        return response.json({
            "found":        True,
            "serialNumber": product["serial_number"],
            "productName":  product["product_name"],
            "artisan":      product.get("artisan",       ""),
            "craft":        product.get("craft",         ""),
            "region":       product.get("region",        ""),
            "material":     product.get("material",      ""),
            "gi_tag":       product.get("gi_tag",        "GI Tag Certified"),
            "registeredOn": product.get("registered_on", ""),
            "category":     product.get("category",      ""),
        })

    return response.json({"found": False})
