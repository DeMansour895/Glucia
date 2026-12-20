from app_ressource import *

DOSSIER = Path(__file__).parent

CHEMIN_CSV = DOSSIER / 
CHEMIN_SCHEMA = DOSSIER / "schema_test.sql"
CHEMIN_DB = DOSSIER / "glucia.db"

connexion = sqlite3.connect(CHEMIN_DB)
try:
    curseur = connexion.cursor()
    sql_schema = CHEMIN_SCHEMA.read_text(encoding="utf-8")
    curseur.executescript(sql_schema)
    connexion.commit()
    print("Base prête et table créée !")
finally:
    connexion.close()

with open(CHEMIN_CSV, mode="r", encoding="utf-8", newline="") as f:

from pathlib import Path
import sqlite3
import csv

# Dossier du script : garantit que les chemins fonctionnent même si le projet est déplacé
DOSSIER = Path(__file__).parent

# Interrupteur de test : True pour vider la table avant essai, False pour préserver l'existant
VIDER_TABLE = False

# Chemins des trois fichiers clés du module d'import
CHEMIN_CSV = DOSSIER / "donnees_sante_abdourahmane.csv"
CHEMIN_SCHEMA = DOSSIER / "schema.sql"
CHEMIN_DB = DOSSIER / "glucia.db"


def lire_colonne(ligne, nom_col, type_col="texte"):
    """Nettoie une cellule CSV et la convertit selon le type SQLite attendu.

    Renvoie None (NULL en SQL) si la cellule est vide afin de ne pas fausser
    les calculs numériques ou statistiques par la suite.
    """
    brute = ligne.get(nom_col, "")
    propre = brute.strip() if brute else ""

    if propre == "":
        return None
    if type_col == "float":
        # Normalise la virgule décimale éventuelle avant conversion en réel
        return float(propre.replace(",", "."))
    if type_col == "int":
        # Passe par float puis int au cas où un entier serait noté avec '.0'
        return int(float(propre.replace(",", ".")))
    return propre


# Requête paramétrée (?) : les noms de colonnes spéciaux sont entre guillemets doubles
requete = '''INSERT INTO donne_dulcisia (
    date, time, "glycemia(g/l)", "post-prandial", "type meal",
    device, bolus, "bolus corr", "bolus auto", basal,
    "basal rate (U/h)", "pump events", "control IQ", "weight(kg)",
    "hba1c(%)", "ketones(mmol/l)", "bloodpressure systolic(mmHg)",
    "bloodpressure diastolic(mmHg)", carb, "meal list",
    "meal description", "sport duration", "sport footstep",
    "sport list", "sport description", "context list",
    "context description"
) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)'''

connexion = sqlite3.connect(CHEMIN_DB)

try:
    curseur = connexion.cursor()

    # Crée la table donne_dulcisia si elle n'existe pas encore (idempotent sur le schéma)
    sql_schema = CHEMIN_SCHEMA.read_text(encoding="utf-8")
    curseur.executescript(sql_schema)
    connexion.commit()
    print("Base prête et table créée !")

    # Nettoyage optionnel réservé aux phases de test contrôlées
    if VIDER_TABLE:
        curseur.execute("DELETE FROM donne_dulcisia")

    # Lecture streaming ligne par ligne : évite de charger tout le CSV en mémoire d'un coup
    with open(CHEMIN_CSV, mode="r", encoding="utf-8", newline="") as f:
        for ligne in csv.DictReader(f):
            # Tuple aligné sur les 27 colonnes de la requête INSERT
            valeurs = (
                lire_colonne(ligne, "date", "texte"),
                lire_colonne(ligne, "time", "texte"),
                lire_colonne(ligne, "glycemia(g/l)", "float"),
                lire_colonne(ligne, "post-prandial", "int"),
                lire_colonne(ligne, "type meal", "float"),
                lire_colonne(ligne, "device", "texte"),
                lire_colonne(ligne, "bolus", "float"),
                lire_colonne(ligne, "bolus corr", "float"),
                lire_colonne(ligne, "bolus auto", "float"),
                lire_colonne(ligne, "basal", "float"),
                lire_colonne(ligne, "basal rate (U/h)", "float"),
                lire_colonne(ligne, "pump events", "texte"),
                lire_colonne(ligne, "control IQ", "texte"),
                lire_colonne(ligne, "weight(kg)", "float"),
                lire_colonne(ligne, "hba1c(%)", "float"),
                lire_colonne(ligne, "ketones(mmol/l)", "float"),
                lire_colonne(ligne, "bloodpressure systolic(mmHg)", "float"),
                lire_colonne(ligne, "bloodpressure diastolic(mmHg)", "float"),
                lire_colonne(ligne, "carb", "float"),
                lire_colonne(ligne, "meal list", "texte"),
                lire_colonne(ligne, "meal description", "texte"),
                lire_colonne(ligne, "sport duration", "float"),
                lire_colonne(ligne, "sport footstep", "int"),
                lire_colonne(ligne, "sport list", "texte"),
                lire_colonne(ligne, "sport description", "texte"),
                lire_colonne(ligne, "context list", "texte"),
                lire_colonne(ligne, "context description", "texte"),
            )
            curseur.execute(requete, valeurs)

    # Valide l'ensemble des insertions en une seule transaction
    connexion.commit()

    # Contrôle post-import : volume total et bornes chronologiques de la base
    curseur.execute("SELECT MIN(date), MAX(date), COUNT(*) FROM donne_dulcisia")
    print("Période et total (min, max, count) :", curseur.fetchone())

finally:
    # Toujours fermer la connexion pour éviter de laisser le fichier .db verrouillé
    connexion.close()    