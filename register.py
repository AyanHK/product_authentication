"""
api/register.py — Vercel serverless function
POST /api/register
Body (JSON): { productName, category, artisan, craft, region, material, manualSerial? }
"""

import sys
import os
import json
import random
import string
from http.server import BaseHTTPRequestHandler
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import database as db


def generate_serial(category: str = "KSH") -> str:
    prefix = (category or "KSH")[:3].upper().replace(" ", "")
    year   = datetime.now().year
    suffix = "".join(random.choices(string.ascii_uppercase + string.digits, k=6))
    return f"{prefix}-{year}-{suffix}"


class handler(BaseHTTPRequestHandler):

    def do_OPTIONS(self):
        # Handle CORS preflight
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin",  "*")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        raw    = self.rfile.read(length)

        try:
            data = json.loads(raw)
        except Exception:
            self._respond(400, {"error": "Request body must be valid JSON"})
            return

        product_name  = (data.get("productName",  "") or "").strip()
        category      = (data.get("category",     "") or "").strip()
        manual_serial = (data.get("manualSerial", "") or "").strip()

        if not product_name or not category:
            self._respond(400, {"error": "productName and category are required"})
            return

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
            self._respond(status, {"error": msg})
            return

        self._respond(200, {"success": True, "serialNumber": serial})

    def _respond(self, status: int, data: dict):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type",   "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)
