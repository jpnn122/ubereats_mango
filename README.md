🚚 Projet de Simulation de Courses (MongoDB Edition)
Ce projet est une simulation de plateforme de livraison (type Uber Eats) basée sur une architecture événementielle (event-driven).

Il simule quatre acteurs principaux qui communiquent non pas directement, mais via une base de données MongoDB :

Le Publicateur : Publie de nouvelles courses à intervalle régulier.

Le Gestionnaire : Surveille les nouvelles courses et gère la sélection des livreurs.

Les Livreurs (xN) : Reçoivent les notifications de courses et envoient leur "meilleur temps" (ETA) pour être sélectionnés.

La Base de Données (MongoDB) : Sert de hub central pour les données et, surtout, pour la communication grâce aux Change Streams.

À l'origine, ce projet a été conçu pour Redis (utilisant Pub/Sub et des Hashes). Il a été entièrement migré vers MongoDB pour tirer parti d'un modèle de données orienté-document plus riche et d'un système d'événements plus robuste.

🏛️ Architecture & Concepts Clés
La magie de ce projet repose sur les MongoDB Change Streams.

Version Redis (Ancienne) : Utilisait PUBLISH / SUBSCRIBE. Si un script (ex: un livreur) plantait, il manquait tous les messages publiés pendant son absence. C'est un système "fire and forget".

Version MongoDB (Actuelle) : Les scripts livreur et gestionnaire ouvrent un Change Stream (.watch()) sur la collection jobs. C'est un "flux" d'événements persistant. Si un script plante, il peut se reconnecter et reprendre le flux là où il s'était arrêté, sans jamais manquer une seule course. C'est une architecture bien plus résiliente.

Les données sont structurées en deux collections MongoDB principales :

merchants : Contient les informations des restaurants (importées du CSV).

jobs : Le cœur du système. Chaque document représente une course, avec son statut (pending, assigned, delivered), sa rémunération, et la liste des livreurs intéressés.

🗂️ Structure du Projet
import.py : Script à usage unique. Lit le fichier Ubereat_US_Merchant.csv et l'importe dans la collection merchants de MongoDB. Il crée également les index géo-spatiaux (2dsphere) nécessaires aux requêtes de proximité.

gestionnaire_(publication_de_courses).py : Simule le "système". Il trouve un restaurant au hasard et crée un nouveau document de course (un "job") dans la base, avec un statut "pending". La rémunération (fee) est aléatoire.

gestionnaire_(sélection_et_suivi).py : Le "cerveau". Il utilise un Change Stream pour détecter instantanément les nouveaux jobs (operationType: 'insert').

Il lance un compte à rebours de 15 secondes.

Pendant ce temps, les livreurs envoient leurs ETA (Temps d'Arrivée Estimé) aléatoires.

Au bout de 15 secondes, il choisit le livreur avec le meilleur ETA et met à jour le statut du job à "assigned".

Il continue de surveiller pour afficher les confirmations de pickup et de delivery.

livreur_(réception_et_confirmation).py : Simule un livreur (peut être lancé plusieurs fois).

Il écoute les nouveaux jobs via un Change Stream.

Il propose la course à l'utilisateur (vous).

Si vous acceptez (o), il génère un ETA aléatoire et l'ajoute à la liste interested_couriers du job.

S'il est sélectionné (assigné), il vous guide pour confirmer la collecte et la livraison.

Absolument. Voici un README complet pour votre projet, axé sur Linux (Ubuntu/Debian) et incluant toutes les commandes de test que nous avons vues.

Copiez-collez simplement ce qui se trouve ci-dessous dans votre fichier README.md sur GitHub.

🚚 Projet de Simulation de Courses (MongoDB Edition)
Ce projet est une simulation de plateforme de livraison (type Uber Eats) basée sur une architecture événementielle (event-driven).

Il simule quatre acteurs principaux qui communiquent non pas directement, mais via une base de données MongoDB :

Le Publicateur : Publie de nouvelles courses à intervalle régulier.

Le Gestionnaire : Surveille les nouvelles courses et gère la sélection des livreurs.

Les Livreurs (xN) : Reçoivent les notifications de courses et envoient leur "meilleur temps" (ETA) pour être sélectionnés.

La Base de Données (MongoDB) : Sert de hub central pour les données et, surtout, pour la communication grâce aux Change Streams.

À l'origine, ce projet a été conçu pour Redis (utilisant Pub/Sub et des Hashes). Il a été entièrement migré vers MongoDB pour tirer parti d'un modèle de données orienté-document plus riche et d'un système d'événements plus robuste.

🏛️ Architecture & Concepts Clés
La magie de ce projet repose sur les MongoDB Change Streams.

Version Redis (Ancienne) : Utilisait PUBLISH / SUBSCRIBE. Si un script (ex: un livreur) plantait, il manquait tous les messages publiés pendant son absence. C'est un système "fire and forget".

Version MongoDB (Actuelle) : Les scripts livreur et gestionnaire ouvrent un Change Stream (.watch()) sur la collection jobs. C'est un "flux" d'événements persistant. Si un script plante, il peut se reconnecter et reprendre le flux là où il s'était arrêté, sans jamais manquer une seule course. C'est une architecture bien plus résiliente.

Les données sont structurées en deux collections MongoDB principales :

merchants : Contient les informations des restaurants (importées du CSV).

jobs : Le cœur du système. Chaque document représente une course, avec son statut (pending, assigned, delivered), sa rémunération, et la liste des livreurs intéressés.

🗂️ Structure du Projet
import.py : Script à usage unique. Lit le fichier Ubereat_US_Merchant.csv et l'importe dans la collection merchants de MongoDB. Il crée également les index géo-spatiaux (2dsphere) nécessaires aux requêtes de proximité.

gestionnaire_(publication_de_courses).py : Simule le "système". Il trouve un restaurant au hasard et crée un nouveau document de course (un "job") dans la base, avec un statut "pending". La rémunération (fee) est aléatoire.

gestionnaire_(sélection_et_suivi).py : Le "cerveau". Il utilise un Change Stream pour détecter instantanément les nouveaux jobs (operationType: 'insert').

Il lance un compte à rebours de 15 secondes.

Pendant ce temps, les livreurs envoient leurs ETA (Temps d'Arrivée Estimé) aléatoires.

Au bout de 15 secondes, il choisit le livreur avec le meilleur ETA et met à jour le statut du job à "assigned".

Il continue de surveiller pour afficher les confirmations de pickup et de delivery.

livreur_(réception_et_confirmation).py : Simule un livreur (peut être lancé plusieurs fois).

Il écoute les nouveaux jobs via un Change Stream.

Il propose la course à l'utilisateur (vous).

Si vous acceptez (o), il génère un ETA aléatoire et l'ajoute à la liste interested_couriers du job.

S'il est sélectionné (assigné), il vous guide pour confirmer la collecte et la livraison.

🚀 Guide d'Installation (Linux - Ubuntu/Debian)
Voici comment configurer l'environnement complet à partir de zéro.

Étape 1 : Installer le Serveur MongoDB
Ouvrez votre terminal bash.

Bash

# Mettre à jour les paquets
sudo apt update

# Installer le serveur MongoDB
sudo apt install -y mongodb

# Démarrer le service MongoDB
sudo systemctl start mongod

# (Optionnel) Activer MongoDB au démarrage
sudo systemctl enable mongod
Étape 2 : Installer Python & les Outils
La plupart des distributions Linux ont déjà Python 3.

Bash

# Installer pip (le gestionnaire de paquets Python) et venv (environnements virtuels)
sudo apt install -y python3-pip python3-venv
Étape 3 : Préparer le Projet
Créez un dossier pour votre projet et entrez dedans.

Bash

mkdir delivery_mongo
cd delivery_mongo
Placez vos 4 fichiers .py et le Ubereat_US_Merchant.csv dans ce dossier.

Créez un environnement virtuel Python (c'est une bonne pratique).

Bash

python3 -m venv venv
Activez l'environnement virtuel. Vous devrez refaire cette étape dans chaque nouveau terminal.

Bash

source venv/bin/activate
(Votre invite de commande devrait maintenant commencer par (venv))

Installez la seule dépendance Python (le pilote MongoDB) :

Bash

pip install pymongo
Étape 4 : ⚠️ L'Étape Critique (Le Replica Set)
Nos scripts gestionnaire et livreur utilisent .watch() (Change Streams). Cela exige que votre base de données locale soit en mode "Replica Set".

Ouvrez un terminal (n'importe où).

Tapez :

Bash

mongosh
L'invite de commande test> va apparaître. Tapez maintenant :

JavaScript

rs.initiate()
Attendez quelques secondes. L'invite va changer en rs0:PRIMARY>.

C'est fait ! Vous pouvez fermer ce terminal (exit). Vous n'aurez plus jamais à refaire cette étape.

🏁 Lancer la Simulation
Vous devez ouvrir 4 terminaux bash (ou 4 onglets de terminal).

Dans chaque terminal, naviguez vers votre dossier et activez l'environnement :

Bash

# Exemple:
cd ~/delivery_mongo
source venv/bin/activate
Terminal 1 : L'Import (à ne lancer qu'une fois)

Bash

python3 import.py
Attendez qu'il affiche "✅ Import MongoDB terminé !".

Terminal 2 : Le Gestionnaire (Suivi & Sélection) N'oubliez pas les guillemets à cause des parenthèses !

Bash

python3 "gestionnaire_(sélection_et_suivi).py"
Il doit afficher "🎧 [Gestionnaire] En écoute...".

Terminal 3 : Le Publicateur de Courses

Bash

python3 "gestionnaire_(publication_de_courses).py"
Il doit afficher "🚀 Publication auto de courses...".

Terminal 4 (et 5, 6...) : Le Livreur Vous pouvez lancer ce script plusieurs fois pour simuler plusieurs livreurs.

Bash

python3 "livreur_(réception_et_confirmation).py" livreur_001
(Dans un autre terminal)

Bash

python3 "livreur_(réception_et_confirmation).py" livreur_002
Vous verrez maintenant les terminaux interagir ! Le Terminal 3 publie, les Terminaux 2 et 4 réagissent.

🔎 Exemples de Requêtes (mongosh)
Pendant que la simulation tourne, ouvrez un nouveau terminal (mongosh) pour interroger la base en direct.

Bash

# Lancez le shell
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
