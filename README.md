
mongosh
JavaScript

// 1. Se connecter à la base
use delivery_db

// 2. Voir un job (n'importe lequel) pour voir la structure
db.jobs.findOne()

// 3. Voir un restaurant (n'importe lequel)
db.merchants.findOne()

// 4. Voir TOUS les jobs qui ont été livrés avec succès
// (C'est là que vous verrez les résultats de votre simulation !)
db.jobs.find({ status: "delivered" })

// 5. Pour les rendre plus lisibles :
db.jobs.find({ status: "delivered" }).pretty()

// 6. Voir tous les jobs en attente (status: "pending")
db.jobs.find({ status: "pending" })

// 7. Voir tous les jobs assignés à un livreur spécifique (ex: "livreur_001")
db.jobs.find({ courier_id: "livreur_001" })

// 8. Compter combien de jobs ont été livrés au total
db.jobs.countDocuments({ status: "delivered" })

// 9. Compter combien de jobs ont expiré (aucun livreur)
db.jobs.countDocuments({ status: "expired" })

// 10. Trouver un restaurant dont le nom contient "Saucy Hen" (recherche regex)
db.merchants.findOne({ name: /Saucy Hen/ })

// 11. 🌟 LA REQUÊTE GÉO-SPATIALE 🌟
// Trouver les 5 restaurants les plus proches d'un point GPS
// (Rappel: L'index "2dsphere" sur "location" rend cela possible et ultra-rapide)

// Coordonnées [longitude, latitude] (ex: près de Alexander City, AL)
var my_location = [-85.95, 32.92]

db.merchants.find({
  location: {
    $near: {
      $geometry: {
         type: "Point" ,
         coordinates: my_location
      },
      $maxDistance: 10000 // 10,000 mètres = 10km
    }
  }
}).limit(5) // Montre les 5 plus proches
