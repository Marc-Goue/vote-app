from flask import Flask, jsonify, request
from flask_cors import CORS
import sqlite3

app = Flask(__name__)
# On configure CORS de manière ultra-permissive pour le développement local
CORS(app, resources={r"/api/*": {"origins": "*"}})

DB_FILE = 'elections.db'

def executer_requete(requete, params=(), fournir_resultat=False, modifier=False):
    """Fonction utilitaire pour gérer proprement les connexions SQLite"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute(requete, params)
    
    resultat = None
    if fournir_resultat:
        resultat = cursor.fetchall()
        
    if modifier:
        conn.commit()
        
    conn.close()
    return resultat

# 1. Route pour récupérer les scores depuis la BDD
@app.route('/api/resultats', methods=['GET'])
def obtenir_resultats():
    try:
        lignes = executer_requete("SELECT nom, voix FROM listes", fournir_resultat=True)
        scores = {nom: voix for nom, voix in lignes}
        return jsonify(scores)
    except Exception as e:
        print(f"❌ Erreur lors de la récupération des résultats : {e}")
        return jsonify({"erreur": str(e)}), 500

# 2. Route pour voter avec vérification de sécurité
@app.route('/api/voter', methods=['POST'])
def enregistrer_vote():
    try:
        donnees = request.get_json()
        if not donnees:
            return jsonify({"statut": "erreur", "message": "Données manquantes."}), 400
            
        identifiant = donnees.get('identifiant', '').strip().upper()
        choix = donnees.get('choix')

        # Vérification 1 : L'identifiant existe-t-il dans la base ?
        membre = executer_requete("SELECT a_vote FROM membres WHERE identifiant = ?", (identifiant,), fournir_resultat=True)
        
        if not membre:
            return jsonify({"statut": "erreur", "message": "Cet identifiant n'est pas inscrit."}), 403

        # Vérification 2 : Est-ce que ce membre a déjà voté ?
        a_vote = membre[0][0]
        if a_vote == 1:
            return jsonify({"statut": "erreur", "message": "Vous avez déjà voté !"}), 400

        # Vérification 3 : Le choix est-il valide ?
        liste_existe = executer_requete("SELECT voix FROM listes WHERE nom = ?", (choix,), fournir_resultat=True)
        if not liste_existe:
            return jsonify({"statut": "erreur", "message": "Option de vote invalide."}), 400

        # Si tout est OK, enregistrement du vote en BDD
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        
        # Étape A : On ajoute la voix
        cursor.execute("UPDATE listes SET voix = voix + 1 WHERE nom = ?", (choix,))
        # Étape B : On marque l'identifiant comme ayant voté
        cursor.execute("UPDATE membres SET a_vote = 1 WHERE identifiant = ?", (identifiant,))
        
        conn.commit()
        conn.close()
        
        return jsonify({"statut": "succes", "message": "Félicitations, votre vote a été validé !"}), 200

    except Exception as e:
        # Cette ligne est magique : elle va écrire la vraie cause du crash dans ton terminal VS Code !
        print(f"❌ CRASH INTERNE DU SERVEUR : {e}")
        return jsonify({"statut": "erreur", "message": f"Erreur interne du serveur : {e}"}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)