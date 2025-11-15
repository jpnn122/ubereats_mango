<img width="1647" height="489" alt="image" src="https://github.com/user-attachments/assets/b7bd37e3-50e4-45b7-94c0-d049d0200266" />

lancez les deux livreurs, le manager puis le publisheur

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
