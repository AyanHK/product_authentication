"""
api/products.py — Vercel serverless function
GET /api/products          → list all products
GET /api/products?q=shawl  → search products
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import database as db


def handler(request, response):
    search   = (request.args.get("q") or "").strip()
    products = db.list_products(search=search)
    return response.json({"products": products, "total": len(products)})
