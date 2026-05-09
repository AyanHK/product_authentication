"""
utils/database.py
-----------------
Supabase client initialisation and helper functions.
All database interactions go through this module.
"""

import os
from supabase import create_client, Client
from dotenv import load_dotenv

load_dotenv()

_supabase_client: Client | None = None


def get_client() -> Client:
    """Return a cached Supabase client, creating it on first call."""
    global _supabase_client
    if _supabase_client is None:
        url = os.environ.get("SUPABASE_URL")
        key = os.environ.get("SUPABASE_KEY")
        if not url or not key:
            raise EnvironmentError(
                "SUPABASE_URL and SUPABASE_KEY must be set in environment variables."
            )
        _supabase_client = create_client(url, key)
    return _supabase_client


# ---------------------------------------------------------------------------
# Product helpers
# ---------------------------------------------------------------------------

def get_all_products(limit: int = 100, offset: int = 0) -> list[dict]:
    """Fetch all verified products from Supabase."""
    client = get_client()
    response = (
        client.table("products")
        .select("*")
        .eq("is_verified", True)
        .range(offset, offset + limit - 1)
        .execute()
    )
    return response.data or []


def get_product_by_id(product_id: str) -> dict | None:
    """Fetch a single product by its UUID."""
    client = get_client()
    response = (
        client.table("products")
        .select("*")
        .eq("id", product_id)
        .single()
        .execute()
    )
    return response.data


def get_product_by_code(auth_code: str) -> dict | None:
    """Fetch a product by its authentication code (used for verify endpoint)."""
    client = get_client()
    response = (
        client.table("products")
        .select("*")
        .eq("auth_code", auth_code)
        .single()
        .execute()
    )
    return response.data


def insert_product(product_data: dict) -> dict:
    """Insert a new product record and return the created row."""
    client = get_client()
    response = client.table("products").insert(product_data).execute()
    return response.data[0] if response.data else {}


# ---------------------------------------------------------------------------
# Manufacturer helpers
# ---------------------------------------------------------------------------

def get_manufacturer_by_id(manufacturer_id: str) -> dict | None:
    """Fetch a manufacturer profile by UUID."""
    client = get_client()
    response = (
        client.table("manufacturers")
        .select("*")
        .eq("id", manufacturer_id)
        .single()
        .execute()
    )
    return response.data


def get_manufacturer_by_email(email: str) -> dict | None:
    """Fetch a manufacturer profile by email (used during registration check)."""
    client = get_client()
    response = (
        client.table("manufacturers")
        .select("*")
        .eq("email", email)
        .single()
        .execute()
    )
    return response.data


def insert_manufacturer(data: dict) -> dict:
    """Insert a new manufacturer record and return the created row."""
    client = get_client()
    response = client.table("manufacturers").insert(data).execute()
    return response.data[0] if response.data else {}


# ---------------------------------------------------------------------------
# Verification log helpers
# ---------------------------------------------------------------------------

def log_verification(product_id: str, ip_address: str | None = None) -> None:
    """Record that a product was verified (for analytics)."""
    client = get_client()
    client.table("verification_logs").insert({
        "product_id": product_id,
        "ip_address": ip_address,
    }).execute()
