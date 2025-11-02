import pymongo
import time, uuid, random, os
# PAS DE 'import math'

# --- CONNEXION MONGODB ---
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
client = pymongo.MongoClient(MONGO_URI)
db = client["delivery_db"]
merchants_collection = db["merchants"]
jobs_collection = db["jobs"]

def get_random_merchant():
    """Récupère un commerçant au hasard depuis MongoDB (efficace)."""
    pipeline = [{ "$sample": { "size": 1 } }]
    result = list(merchants_collection.aggregate(pipeline))
    if not result:
        return None
    return result[0]

def publier_course(merchant):
    """Crée un document de course et l'insère dans MongoDB."""
    job_id = str(uuid.uuid4())
    
    try:
        lat = merchant["location"]["coordinates"][1]
        lng = merchant["location"]["coordinates"][0]
    except (KeyError, IndexError, TypeError):
        print(f"⚠️ Coordonnées invalides pour {merchant.get('name')}. On passe.")
        return None

    pickup = {"lat": lat, "lng": lng}
    dropoff = {
        "lat": lat + random.uniform(0.001, 0.02),
        "lng": lng + random.uniform(0.001, 0.02)
    }
    
    # --- MODIFIÉ : Tarification redevient aléatoire ---
    fee = round(random.uniform(5.0, 15.0), 2)

    job_document = {
        "_id": job_id,
        "merchant_id": merchant["_id"],
        "status": "pending",
        "fee": fee, # <--- MODIFIÉ
        "pickup": {"type": "Point", "coordinates": [pickup['lng'], pickup['lat']]},
        "dropoff": {"type": "Point", "coordinates": [dropoff['lng'], dropoff['lat']]},
        # 'distance_km' a été supprimé
        "created_at": time.time(),
        "interested_couriers": [],
        "courier_id": None,
        "assigned_at": None,
        "picked_up_at": None,
        "delivered_at": None
    }
    
    jobs_collection.insert_one(job_document)
    print(f"🆕 Course publiée : {job_id} (Fee: {fee} €)")
    return job_id

if __name__ == "__main__":
    print("🚀 Publication auto de courses (MongoDB) (Ctrl+C pour arrêter)")
    try:
        while True:
            merchant = get_random_merchant()
            if not merchant:
                print("⚠️ Aucun restaurant. Lancez import.py.")
                time.sleep(35)
                continue
            
            publier_course(merchant)
            time.sleep(random.uniform(30, 40))
            
    except KeyboardInterrupt:
        print("\n🛑 Arrêt du publicateur.")
    except pymongo.errors.PyMongoError as e:
        print(f"Erreur MongoDB: {e}")