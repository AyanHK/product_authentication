# 🌿 Kashmir Authenticity Portal

A Flask + Supabase web application that allows buyers to verify the
authenticity of genuine Kashmiri products and manufacturers to register
and list their crafts.

---

## Project Structure

```
project/
├── main.py                  ← Flask app + Vercel entry point
├── requirements.txt
├── runtime.txt              ← python-3.11
├── vercel.json              ← Vercel build & route config
├── .env.example             ← Copy to .env and fill in secrets
│
├── api/
│   ├── __init__.py
│   ├── products.py          ← GET/POST /api/products
│   ├── register.py          ← GET/POST /api/register
│   └── verify.py            ← GET/POST /api/verify
│
├── utils/
│   ├── __init__.py
│   ├── database.py          ← Supabase client + all DB helpers
│   └── manufacturer_tool.py ← Validation, hashing, code generation
│
├── templates/
│   ├── index.html
│   ├── verify.html
│   ├── register.html
│   └── products.html
│
└── static/
    ├── css/style.css
    └── js/main.js
```

---

## Required Environment Variables

| Variable        | Description                                          |
|-----------------|------------------------------------------------------|
| `SUPABASE_URL`  | Your Supabase project URL (from Settings → API)      |
| `SUPABASE_KEY`  | Supabase anon or service-role key                    |
| `SECRET_KEY`    | A random secret string for Flask sessions            |
| `FLASK_DEBUG`   | Set to `true` for local dev, `false` in production   |

Copy `.env.example` to `.env` and fill in the values.

---

## Running Locally

```bash
# 1. Clone / unzip the project
cd project

# 2. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set up environment variables
cp .env.example .env
# Edit .env with your Supabase credentials and secret key

# 5. Run the Flask development server
python main.py
# App runs at http://localhost:5000
```

---

## Deploying to Vercel

### Prerequisites
- [Vercel CLI](https://vercel.com/docs/cli) installed: `npm i -g vercel`
- A Vercel account connected to your Git provider (or use the CLI)

### Steps

```bash
# 1. Install Vercel CLI (if not already)
npm install -g vercel

# 2. Login
vercel login

# 3. Deploy from the project directory
vercel

# 4. Add environment variables via Vercel dashboard OR CLI:
vercel env add SUPABASE_URL
vercel env add SUPABASE_KEY
vercel env add SECRET_KEY

# 5. Re-deploy with secrets applied
vercel --prod
```

The `vercel.json` already configures:
- **Build:** `@vercel/python` using `main.py` as the entry point
- **Routes:** All requests (`/.*`) are routed to `main.py`

This means both the frontend pages (`/`, `/verify`, `/products`, `/register`)
and the API routes (`/api/verify`, `/api/products`, `/api/register`) all
work through a single Flask application — no serverless function splitting.

---

## Supabase Database Schema

Create these tables in your Supabase project:

```sql
-- Manufacturers
create table manufacturers (
  id           uuid primary key default gen_random_uuid(),
  name         text not null,
  email        text not null unique,
  phone        text,
  business_name text,
  address      text,
  website      text,
  description  text,
  password_hash text,
  is_approved  boolean default false,
  created_at   timestamptz default now()
);

-- Products
create table products (
  id              uuid primary key default gen_random_uuid(),
  manufacturer_id uuid references manufacturers(id),
  name            text not null,
  category        text,
  description     text,
  image_url       text,
  origin          text default 'Kashmir',
  materials       text,
  auth_code       text not null unique,
  is_verified     boolean default false,
  created_at      timestamptz default now()
);

-- Verification logs (analytics)
create table verification_logs (
  id         bigserial primary key,
  product_id uuid references products(id),
  ip_address text,
  verified_at timestamptz default now()
);
```

---

## API Reference

| Method | Route                    | Description                          |
|--------|--------------------------|--------------------------------------|
| GET    | `/api/products`          | List all verified products           |
| GET    | `/api/products/<id>`     | Get single product by UUID           |
| POST   | `/api/products`          | Submit a new product for review      |
| GET    | `/api/verify?code=KAP-XX`| Verify a product by auth code        |
| POST   | `/api/verify`            | Verify a product (code in JSON body) |
| GET    | `/api/register?email=…`  | Check if email is registered         |
| POST   | `/api/register`          | Register a new manufacturer          |
| GET    | `/health`                | Health check                         |

---

## Why It Was Failing on Vercel (Root Causes Fixed)

1. **No `vercel.json`** or misconfigured routes → all requests returned `NOT_FOUND`
2. **API files were top-level** (`register.py`, `verify.py`) but `main.py` tried
   to import from `api/` package — import paths were broken
3. **No `api/__init__.py`** so Python didn't recognise `api/` as a package
4. **`flask-cors` missing** from `requirements.txt` causing a startup crash
5. **`main.py` was not a proper WSGI entry point** — Vercel needs a module-level
   `app` object, not just `app.run()` guarded by `if __name__ == '__main__'`
6. **`runtime.txt` format** was sometimes `python3.11` instead of `python-3.11`
