from pymongo import MongoClient
from datetime import datetime
from dotenv import load_dotenv
import os

# LOAD ENV
load_dotenv()

# CONFIG
MONGO_URI = os.getenv("MONGO_URI")
DB_NAME = os.getenv("DB_NAME")
COLLECTION_NAME = os.getenv("COLLECTION_NAME")

# MONGO CLIENT
client = MongoClient(
    MONGO_URI,
    serverSelectionTimeoutMS=30000,
    connectTimeoutMS=30000,
    socketTimeoutMS=30000
)

# ─────────────────────────────────────────────
# GET COLLECTION
# ─────────────────────────────────────────────
def get_collection():

    db = client[DB_NAME]

    return db[COLLECTION_NAME]

# ─────────────────────────────────────────────
# SAVE ENTRY
# ─────────────────────────────────────────────
def save_entry(country, aad_dict):

    collection = get_collection()

    document = {
        "country": country.strip().upper(),
        "aad": aad_dict,
        "saved_at": datetime.utcnow()
    }

    result = collection.insert_one(document)

    return result.inserted_id

# ─────────────────────────────────────────────
# SEARCH ENTRIES
# ─────────────────────────────────────────────
def search_entries(query):

    collection = get_collection()

    all_keys = get_all_aad_keys()

    if not all_keys:
        return []

    search_conditions = []

    for key in all_keys:

        # SEARCH VALUES
        search_conditions.append({
            f"aad.{key}": {
                "$regex": query,
                "$options": "i"
            }
        })

        # SEARCH KEY NAMES
        if query.lower() in key.lower():

            search_conditions.append({
                f"aad.{key}": {
                    "$exists": True
                }
            })

    # SEARCH COUNTRY
    search_conditions.append({
        "country": {
            "$regex": query,
            "$options": "i"
        }
    })

    results = collection.find({
        "$or": search_conditions
    })

    return list(results)

# ─────────────────────────────────────────────
# GET ALL AAD KEYS
# ─────────────────────────────────────────────
def get_all_aad_keys():

    collection = get_collection()

    pipeline = [
        {"$project": {"aad": 1}},
        {"$limit": 1000}
    ]

    docs = list(collection.aggregate(pipeline))

    keys = set()

    for doc in docs:

        if "aad" in doc and isinstance(doc["aad"], dict):

            keys.update(doc["aad"].keys())

    return list(keys)

# ─────────────────────────────────────────────
# SMART AUTOCOMPLETE SUGGESTIONS
# ─────────────────────────────────────────────
def get_suggestions(query):

    all_keys = get_all_aad_keys()

    query = query.lower().strip()

    matched = []

    for key in all_keys:

        lower_key = key.lower()

        # DIRECT MATCH
        if query in lower_key:

            matched.append(key)

            continue

        # FUZZY MATCH
        idx = 0

        for char in lower_key:

            if idx < len(query) and char == query[idx]:
                idx += 1

        if idx == len(query):
            matched.append(key)

    matched = sorted(list(set(matched)))

    return matched[:8]

# ─────────────────────────────────────────────
# CHECK DUPLICATE
# ─────────────────────────────────────────────
def check_duplicate(country, aad_dict):

    collection = get_collection()

    existing = collection.find_one({
        "country": country.strip().upper(),
        "aad": aad_dict
    })

    return existing is not None

# ─────────────────────────────────────────────
# STATS
# ─────────────────────────────────────────────
def get_stats():

    collection = get_collection()

    return {
        "total_entries": collection.count_documents({}),
        "total_countries": len(collection.distinct("country")),
        "total_keys": len(get_all_aad_keys())
    }