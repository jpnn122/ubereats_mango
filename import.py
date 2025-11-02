import csv
import pymongo
from pymongo.errors import BulkWriteError
import os

# --- CONNEXION À MONGODB ---
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
client = pymongo.MongoClient(MONGO_URI)
db = client["delivery_db"]
merchants_collection = db["merchants"]

print("Connexion à MongoDB réussie...")

try:
    merchants_collection.create_index([("location", pymongo.GEOSPHERE)])
    merchants_collection.create_index([("loc_number", pymongo.ASCENDING)], unique=True)
except pymongo.errors.OperationFailure as e:
    print(f"Info : Les index existent déjà ou une erreur est survenue (ce n'est pas grave): {e}")

merchants_to_insert = []
csv_file_name = "Ubereat_US_Merchant.csv"

if not os.path.exists(csv_file_name):
    print(f"ERREUR: Fichier {csv_file_name} introuvable.")
    exit()

with open(csv_file_name, newline='', encoding='utf-8') as csvfile:
    reader = csv.DictReader(csvfile)
    for row in reader:
        try:
            loc_id = row.get("loc_number") or row.get("store_uuid") or f"idx_{row.get('index')}"
            
            doc = {
                "_id": loc_id,
                "name": row.get("loc_name"),
                "address": row.get("address"),
                "city": row.get("city"),
                "state": row.get("state"),
                "location": {
                    "type": "Point",
                    "coordinates": [
                        float(row.get("longitude", row.get("Longitude", 0))),
                        float(row.get("latitude", row.get("Latitude", 0)))
                    ]
                },
                "url": row.get("url"),
                "price_bucket": row.get("price_bucket")
            }
            merchants_to_insert.append(doc)
        except (ValueError, TypeError):
            print(f"⚠️ Données invalides pour {row.get('loc_name')}, ligne ignorée.")

if merchants_to_insert:
    try:
        print(f"Insertion de {len(merchants_to_insert)} documents...")
        merchants_collection.insert_many(merchants_to_insert, ordered=False)
    except BulkWriteError as bwe:
        errors = len(bwe.details['writeErrors'])
        print(f"Erreurs d'insertion (doublons probables) : {errors} documents ignorés.")
        print(f"{len(merchants_to_insert) - errors} documents insérés.")

print("✅ Import MongoDB terminé !")