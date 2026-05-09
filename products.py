"""
api/products.py — Vercel serverless function
GET /api/products          → list all products
GET /api/products?q=shawl  → search products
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
        params   = parse_qs(urlparse(self.path).query)
        search   = (params.get("q", [""])[0]).strip()
        products = db.list_products(search=search)

        body = json.dumps({"products": products, "total": len(products)}).encode()
        self.send_response(200)
        self.send_header("Content-Type",   "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)
