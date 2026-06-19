import sqlite3

def initialiser_bdd():
    # Connexion à la base de données (crée le fichier s'il n'existe pas)
    conn = sqlite3.connect('elections.db')
    cursor = conn.cursor()

    # 1. Création de la table des listes (candidats)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS listes (
            nom TEXT PRIMARY KEY,
            voix INTEGER DEFAULT 0
        )
    ''')

    # 2. Création de la table des membres du club
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS membres (
            identifiant TEXT PRIMARY KEY,
            a_vote INTEGER DEFAULT 0
        )
    ''')

    # 3. Insertion des candidats (efface et réinsère pour repartir à zéro au besoin)
    cursor.execute("DELETE FROM listes")
    candidates = [("Liste A", 0), ("Liste B", 0), ("Nul", 0)]
    cursor.executemany("INSERT INTO listes VALUES (?, ?)", candidates)

    # 4. Inscription des  membres qui doivent voter
    cursor.execute("DELETE FROM membres")
    membres_test = [
        ("A001", 0),
        ("A002", 0),
        ("A003", 0),
        # On peut ajouter les identifiant ici !
    ]
    cursor.executemany("INSERT INTO membres VALUES (?, ?)", membres_test)

    conn.commit()
    conn.close()
    print("✅ Base de données initialisée avec succès ! Le fichier 'elections.db' a été créé.")

if __name__ == '__main__':
    initialiser_bdd()
