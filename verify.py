"""
api/verify.py — Vercel serverless function
GET /api/verify?serial=KSH-2024-001
Returns product details if found, or {"found": false}.
"""

import sys
import os
import json
from http.server import BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import database as db


class handler(BaseHTTPRequestHandler):

    def do_GET(self):
        # Parse the serial number from the query string
        params = parse_qs(urlparse(self.path).query)
        serial = (params.get("serial", [""])[0]).strip().upper()

        if not serial:
            self._respond(400, {"error": "serial parameter is required"})
            return

        product = db.get_product(serial)

        if product:
            self._respond(200, {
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
        else:
            self._respond(200, {"found": False})

    def _respond(self, status: int, data: dict):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type",  "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)
