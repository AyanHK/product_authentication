"""
api/register.py — Vercel serverless function
POST /api/register
Body (JSON): { productName, category, artisan, craft, region, material, manualSerial? }
Registers a new product and returns the assigned serial number.
"""

import sys
import os
import json
import random
import string
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import database as db


def generate_serial(category: str = "KSH") -> str:
    prefix = (category or "KSH")[:3].upper().replace(" ", "")
    year   = datetime.now().year
    suffix = "".join(random.choices(string.ascii_uppercase + string.digits, k=6))
    return f"{prefix}-{year}-{suffix}"


def handler(request, response):
    if request.method == "OPTIONS":
        # Let the browser's preflight check through
        return response.send("", 200)

    try:
        data = request.json
    except Exception:
        response.status_code = 400
        return response.json({"error": "Request body must be valid JSON"})

    if not data:
        response.status_code = 400
        return response.json({"error": "No data received"})

    product_name  = (data.get("productName",  "") or "").strip()
    category      = (data.get("category",     "") or "").strip()
    manual_serial = (data.get("manualSerial", "") or "").strip()

    if not product_name or not category:
        response.status_code = 400
        return response.json({"error": "productName and category are required"})

    serial = (manual_serial or generate_serial(category)).upper()

    record = {
        "serial_number": serial,
        "product_name":  product_name,
        "category":      category,
        "artisan":       data.get("artisan",  "Unknown Artisan"),
        "craft":         data.get("craft",    category),
        "region":        data.get("region",   "Kashmir"),
        "material":      data.get("material", ""),
        "gi_tag":        "GI Tag Certified",
        "registered_on": datetime.now().strftime("%B %Y"),
    }

    ok, msg = db.insert_product(record, imported_from="API")
    if not ok:
        status = 409 if "already exists" in msg else 400
        response.status_code = status
        return response.json({"error": msg})

    return response.json({"success": True, "serialNumber": serial})
