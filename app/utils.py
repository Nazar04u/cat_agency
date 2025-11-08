import requests
from cachetools import TTLCache, cached

API_URL = "https://api.thecatapi.com/v1/breeds"

_breeds_cache = TTLCache(maxsize=1, ttl=3600)

@cached(_breeds_cache)
def get_cat_breeds() -> list:
    """Return the list of breed dicts from TheCatAPI (cached)."""
    resp = requests.get(API_URL, timeout=5)
    resp.raise_for_status()
    return resp.json()

def is_valid_breed(breed_name: str) -> bool:
    breeds = get_cat_breeds()
    names = {b.get("name") for b in breeds if "name" in b}
    return breed_name in names
    