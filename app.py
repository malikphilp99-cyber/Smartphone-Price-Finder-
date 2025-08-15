import os, asyncio
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from typing import Optional

# --------- Mock marketplace adapters ---------
async def adapter_amazon(query: str, condition: str, country: str):
    return [{
        "source": "Amazon",
        "title": f"{query} - {'Neuf' if condition=='new' else 'Occasion'}",
        "price": 579.0 if condition=='new' else 0,
        "currency": "EUR",
        "url": "https://amazon.example/item",
        "condition": condition,
        "lat": 48.8566, "lon": 2.3522
    }]

async def adapter_ebay(query: str, condition: str, country: str):
    return [{
        "source": "eBay",
        "title": f"{query}",
        "price": 469.0 if condition=='used' else 0,
        "currency": "EUR",
        "url": "https://ebay.example/item",
        "condition": "used",
        "lat": 50.8503, "lon": 4.3517
    }]

async def adapter_galaxus(query: str, condition: str, country: str):
    return [{
        "source": "Galaxus",
        "title": f"{query}",
        "price": 529.0 if condition=='new' else 0,
        "currency": "CHF",
        "url": "https://galaxus.example/item",
        "condition": "new",
        "lat": 47.3769, "lon": 8.5417
    }]

async def adapter_apple_store(query: str, condition: str, country: str):
    return [{
        "source": "Apple Store",
        "title": f"{query} (Apple)",
        "price": 749.0 if condition=='new' else 0,
        "currency": "EUR",
        "url": "https://apple.example/item",
        "condition": "new",
        "lat": 46.2044, "lon": 6.1432
    }]

MARKETPLACES = [adapter_amazon, adapter_ebay, adapter_galaxus, adapter_apple_store]

POSTAL_TO_COORD = {
    "75001": (48.864716, 2.349014),  # Paris
    "1204": (46.204391, 6.143158),   # Genève
    "10115": (52.532, 13.384),       # Berlin
    "8001": (47.3769, 8.5417),       # Zurich
    "69001": (45.764043,4.835659),   # Lyon
}

def haversine(lat1, lon1, lat2, lon2):
    from math import radians, sin, cos, atan2, sqrt
    R = 6371.0
    dphi = radians(lat2 - lat1); dl = radians(lon2 - lon1)
    phi1 = radians(lat1); phi2 = radians(lat2)
    a = sin(dphi/2)**2 + cos(phi1)*cos(phi2)*sin(dl/2)**2
    return 2*R*atan2(sqrt(a), sqrt(1-a))

app = FastAPI(title="SmartphonePrice – RenderFix")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/ping")
async def ping():
    return {"status": "ok"}

@app.get("/api/find")
async def find(
    q: str,
    condition: str = Query("new", pattern="^(new|used|refurbished)$"),
    postal: Optional[str] = None,
    radius_km: float = 100.0,
    country: str = "CH",
):
    tasks = [m(q, condition, country) for m in MARKETPLACES]
    results_nested = await asyncio.gather(*tasks)
    offers = [o for sub in results_nested for o in sub if (o.get("price") or 0) > 0]

    user_coords = POSTAL_TO_COORD.get(postal) if postal else None
    if user_coords:
        for o in offers:
            lat, lon = o.get("lat"), o.get("lon")
            if lat and lon:
                o["distance_km"] = round(haversine(user_coords[0], user_coords[1], lat, lon), 1)

    for o in offers:
        o.setdefault("currency", "EUR")

    offers_sorted = sorted(offers, key=lambda x: x["price"])
    return {
        "query": q, "condition": condition, "postal": postal, "radius_km": radius_km,
        "count": len(offers_sorted), "offers": offers_sorted
    }

# Serve frontend AFTER routes so /api/* is not shadowed
FRONTEND_DIR = os.path.join(os.path.dirname(__file__), "frontend")
app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="static")
