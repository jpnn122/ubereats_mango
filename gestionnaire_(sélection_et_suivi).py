import pymongo
import time, random, os, sys, threading

# --- CONNEXION MONGODB ---
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
client = pymongo.MongoClient(MONGO_URI)
db = client["delivery_db"]
jobs_collection = db["jobs"]

def selectionner_livreur(job_id: str, fenetre_interets_sec=15):
    """
    (Appelée dans un thread)
    Attend X secondes, puis sélectionne le meilleur livreur (meilleur ETA).
    """
    print(f"⏰ [{job_id}] Attente de {fenetre_interets_sec}s pour les intérêts...")
    time.sleep(fenetre_interets_sec)

    job = jobs_collection.find_one({"_id": job_id, "status": "pending"})

    if not job:
        print(f"ℹ️ [{job_id}] Course introuvable ou n'est plus 'pending'.")
        return

    interested_list = job.get("interested_couriers")
    
    if not interested_list or len(interested_list) == 0:
        print(f"😞 [{job_id}] Aucun livreur intéressé. La course expire.")
        jobs_collection.update_one({"_id": job_id}, {"$set": {"status": "expired"}})
        return

    # --- MODIFIÉ : Sélection du meilleur ETA (ETA est maintenant aléatoire) ---
    try:
        # La liste est toujours [{'id': 'c123', 'eta': 8}, {'id': 'c456', 'eta': 5}]
        meilleur_candidat = min(interested_list, key=lambda x: x.get('eta', 99))
        selected_courier = meilleur_candidat.get('id')
        
        if not selected_courier:
             raise ValueError("Données de candidat invalides")
             
        print(f"👍 [{job_id}] Sélection de {selected_courier} (meilleur ETA: {meilleur_candidat.get('eta')} min) parmi {len(interested_list)} candidats.")
        
    except (ValueError, TypeError) as e:
        print(f"⚠️ Erreur de tri des ETA ({e}), la course expire.")
        jobs_collection.update_one({"_id": job_id}, {"$set": {"status": "expired"}})
        return

    # --- Assignation Atomique ---
    result = jobs_collection.update_one(
        { "_id": job_id, "status": "pending" },
        { "$set": {
            "courier_id": selected_courier,
            "status": "assigned",
            "assigned_at": time.time()
        }}
    )

    if result.modified_count == 1:
        print(f"✅ [{job_id}] Course assignée à {selected_courier}.")
    else:
        print(f"ℹ️ [{job_id}] Assignation échouée (un autre process a été plus rapide).")

def boucle_principale_suivi():
    """Écoute tous les changements pour le monitoring ET pour déclencher la sélection."""
    print("🎧 [Gestionnaire] En écoute des 'insert' et 'update' (MongoDB)...")
    
    try:
        with jobs_collection.watch() as stream:
            for change in stream:
                operation = change['operationType']
                
                if operation == 'insert':
                    job = change['fullDocument']
                    job_id = job['_id']
                    print(f"\n🆕 Nouveau job détecté : {job_id}. Lancement de la sélection...")
                    
                    thread = threading.Thread(
                        target=selectionner_livreur, 
                        args=(job_id, 15), # 15 secondes pour répondre
                        daemon=True
                    )
                    thread.start()

                elif operation == 'update':
                    updated_fields = change.get('updateDescription', {}).get('updatedFields', {})
                    if "status" not in updated_fields:
                        continue 

                    job_id = change['documentKey']['_id']
                    new_status = updated_fields["status"]

                    if new_status == "picked_up":
                        print(f"Monitor 🛍️  [SUIVI] {job_id} a été récupéré.")
                    elif new_status == "delivered":
                        print(f"Monitor 🏁 [SUIVI] {job_id} a été livré.")
                    elif new_status == "expired":
                        print(f"Monitor 😞 [SUIVI] {job_id} a expiré sans livreur.")

    except pymongo.errors.PyMongoError as e:
        print(f"ERREUR Change Stream: {e}")
        print("Tentative de reconnexion dans 10s...")
        time.sleep(10)
    except KeyboardInterrupt:
        print("\n🛑 Arrêt du moniteur de suivi.")

if __name__ == "__main__":
    boucle_principale_suivi()