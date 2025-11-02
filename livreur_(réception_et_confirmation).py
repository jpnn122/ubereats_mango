import pymongo
import time, random, sys, os
# PAS DE 'import math'

# --- CONNEXION MONGODB ---
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
client = pymongo.MongoClient(MONGO_URI)
db = client["delivery_db"]
jobs_collection = db["jobs"]


# --- INITIALISATION ---
courier_id = sys.argv[1] if len(sys.argv) > 1 else f"c{random.randint(100,999)}"
current_job_id = None

def repondre_interet(job_id):
    """Signale son intérêt en envoyant un objet avec un ETA aléatoire."""
    
    # --- MODIFIÉ : L'ETA est maintenant aléatoire ---
    eta_perso = random.randint(3, 15) # Simule un ETA entre 3 et 15 min
    
    print(f"➡️  [{courier_id}] Je suis intéressé par {job_id} (ETA estimé: {eta_perso} min).")
    
    courier_data = {"id": courier_id, "eta": eta_perso}
    
    result = jobs_collection.update_one(
        { "_id": job_id, "status": "pending" },
        { "$addToSet": { "interested_couriers": courier_data } }
    )
    if result.modified_count == 0:
        print(f"ℹ️ [{courier_id}] Trop tard ! La course n'est plus 'pending'.")

def confirmer_recuperation(job_id):
    """Met à jour le statut du job à 'picked_up'."""
    print(f"🛍️  [{courier_id}] Commande {job_id} récupérée.")
    jobs_collection.update_one(
        { "_id": job_id, "courier_id": courier_id },
        { "$set": { "status": "picked_up", "picked_up_at": time.time() } }
    )

def confirmer_livraison(job_id):
    """Met à jour le statut du job à 'delivered'."""
    print(f"🏁 [{courier_id}] Commande {job_id} livrée.")
    jobs_collection.update_one(
        { "_id": job_id, "courier_id": courier_id },
        { "$set": { "status": "delivered", "delivered_at": time.time() } }
    )

def boucle_principale():
    global current_job_id
    print(f"🚴 [{courier_id}] En ligne. En écoute des courses...")
    
    try:
        with jobs_collection.watch() as stream:
            for change in stream:
                if current_job_id and change['operationType'] == 'insert':
                    continue

                if change['operationType'] == 'insert':
                    job = change['fullDocument']
                    job_id = job['_id']
                    if job.get("courier_id"):
                        continue
                        
                    # --- MODIFIÉ : Filtre de distance et affichage de la distance supprimés ---
                    
                    print(f"\n🔔 Nouveau job détecté : {job_id}")
                    print(f"  • Rétribution:        {job.get('fee')} €")
                    
                    try:
                        choix = input("Acceptez-vous cette course ? (o/n) : ").strip().lower()
                        if choix == "o":
                            repondre_interet(job_id)
                        else:
                            print(f"ℹ️ [{courier_id}] Course ignorée.")
                    except EOFError:
                        print("Mode non-interactif, impossible d'accepter.")
                
                elif change['operationType'] == 'update':
                    updated_doc = jobs_collection.find_one({"_id": change['documentKey']['_id']})
                    if not updated_doc: continue

                    job_id = updated_doc['_id']
                    
                    if updated_doc.get('courier_id') == courier_id and \
                       updated_doc.get('status') == 'assigned' and \
                       current_job_id is None:
                        
                        print(f"\n✅ [{courier_id}] Vous avez été sélectionné pour {job_id} (Meilleur ETA)!")
                        current_job_id = job_id
                        
                        try:
                            time.sleep(random.uniform(3, 6))
                            input("Appuyez sur Entrée pour confirmer la récupération...")
                            confirmer_recuperation(current_job_id)

                            time.sleep(random.uniform(5, 10))
                            input("Appuyez sur Entrée pour confirmer la livraison...")
                            confirmer_livraison(current_job_id)

                            print(f"\n🎉 [{courier_id}] Mission accomplie. En attente.")
                            current_job_id = None
                        except EOFError:
                            print("Mode non-interactif, confirmation auto...")
                            confirmer_recuperation(current_job_id)
                            time.sleep(5)
                            confirmer_livraison(current_job_id)
                            current_job_id = None

    except pymongo.errors.PyMongoError as e:
        print(f"ERREUR Change Stream: {e}")
        print("Tentative de reconnexion dans 10s...")
        time.sleep(10)
    except KeyboardInterrupt:
        print(f"\n🛑 [{courier_id}] Arrêt du livreur.")

if __name__ == "__main__":
    boucle_principale()