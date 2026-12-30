from app_ressource import *
from database import con, curseur, create_database

# VAR GLOBALE
DOSSIER = Path(__file__).parent # Dossier du script : garantit que les chemins fonctionnent même si le projet est déplacé
INTERFACE_GRAPHIQUE = False # pr le moment en false
VIDER_TABLE = False # Interrupteur de test : True pour vider la table avant essai, False pour préserver l'existant

def lire_colonne(ligne, nom_col, type_col="texte"):
    """
        Nettoie une cellule CSV et la convertit selon le type SQLite attendu.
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

def start_app():
    global VIDER_TABLE
    print("TIPS -> Si vous n'entrez rien dans le input, le nom par défaut sera : 'donnees_sante_abdourahmane.csv'")
    fichier_csv = input("Veuillez entrer le nom du fichier (ex: donnees.csv) : ").strip().strip('"').strip("'") # on enleve les espaces et les guillemets au début et à la fin

    if fichier_csv == "":
        fichier_csv = "donnees_sante_abdourahmane.csv"

    CHEMIN_CSV = DOSSIER / fichier_csv # Chemins des trois fichiers clés du module d'import

    try:
        # Contrôle rapide du schéma réel de la table avant import
        curseur.execute("PRAGMA table_info(donne_dulcisia)")
        print("Colonnes SQLite :", [col[1] for col in curseur.fetchall()])

        # Nettoyage optionnel réservé aux phases de test contrôlées
        if VIDER_TABLE:
            curseur.execute("DELETE FROM donne_dulcisia")

        # Lecture streaming ligne par ligne : évite de charger tout le CSV en mémoire d'un coup
        print(f"\n• Lecture de {fichier_csv} en cours...")
        dernier_basal_rate = None
        with open(CHEMIN_CSV, mode="r", encoding="utf-8", newline="") as f:
            for ligne in csv.DictReader(f):
                basal_rate = lire_colonne(ligne, "basal rate (U/h)", "float")
                if basal_rate is not None:
                    dernier_basal_rate = basal_rate
                else:
                    basal_rate = dernier_basal_rate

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
                    basal_rate,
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
                    lire_colonne(ligne, "sport-duration", "float"),
                    lire_colonne(ligne, "sport-footstep", "int"),
                    lire_colonne(ligne, "sport list", "texte"),
                    lire_colonne(ligne, "sport description", "texte"),
                    lire_colonne(ligne, "context list", "texte"),
                    lire_colonne(ligne, "context description", "texte"),
                )
                # Requete à la bdd pour insérer les valeurs dans la table donne_dulcisia
                requete = '''INSERT INTO donne_dulcisia (
                            date, time, "glycemia(g/l)", "post-prandial", "type-meal",
                            device, bolus, "bolus corr", "bolus auto", basal,
                            "basal-rate (U/h)", "pump-events", "control-IQ", "weight(kg)",
                            "hba1c(%)", "ketones(mmol/l)", "bloodpressure systolic(mmHg)",
                            "bloodpressure diastolic(mmHg)", carb, "meal-list",
                            "meal-description", "sport-duration", "sport-footstep",
                            "sport-list", "sport-description", "context-list",
                            "context-description"
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)'''
                curseur.execute(requete, valeurs)

        # Valide l'ensemble des insertions en une seule transaction
        con.commit()

        # Contrôle post-import : volume total et bornes chronologiques de la base
        curseur.execute("SELECT MIN(date), MAX(date), COUNT(*) FROM donne_dulcisia")
        print("Période et total (min, max, count) :", curseur.fetchone())

    except sqlite3.Error as e:
        print("ERREUR SQLITE :", type(e).__name__, e)
        messagebox.showerror("Erreur", f"Erreur de base de données lors de l'import CSV !\n{e}")
        return
    except Exception as e:
        print("ERREUR IMPORT :", type(e).__name__, e)
        messagebox.showerror("Erreur", f"Une erreur s'est produite lors de l'import CSV !\n{e}")
        return

if __name__ == "__main__":
    if INTERFACE_GRAPHIQUE == True:
        ctk.set_appearance_mode("Dark")
        app = ctk.CTk(fg_color=COLOR_BG)
        app.geometry("1050x600")
        app.title("Glucia")

    create_database()

    if INTERFACE_GRAPHIQUE == True:
        app.protocol("WM_DELETE_WINDOW", lambda: fermer_app(app, con))
        app.bind("<Control-w>", lambda event: fermer_app(app, con)) # event c'est pour recup l'event du clavier
        app.after(450, lambda: app.state("zoomed"))
        app.bind("<Escape>", lambda event: app.state("normal"))
        app.mainloop()

    start_app()

def calculer_borne(connexion, nb_jour):
    """Calcule une fenêtre calendaire inclusive de `nb_jour` jours se terminant
    sur la date la plus récente enregistrée dans `donne_dulcisia`.
    Retourne un tuple (date_debut, date_fin) au format 'YYYY-MM-DD',
    ou None si la base est vide ou si la borne inférieure est incalculable.
    """
    if not (isinstance(nb_jour, int) and nb_jour >= 1) or isinstance(nb_jour, bool):
        raise ValueError("nb_jour doit être un entier strictement positif (>= 1).")

    curseur_local = connexion.cursor()
    curseur_local.execute("SELECT MAX(date) FROM donne_dulcisia")
    max_date_str = curseur_local.fetchone()[0]

    if max_date_str is None:
        return None

    decalage = f"-{nb_jour - 1} days"

    curseur_local.execute("SELECT date(?, ?)", (max_date_str, decalage))
    min_date_str = curseur_local.fetchone()[0]

    if min_date_str is None:
        return None

    encadrement_date = (min_date_str, max_date_str)
    return encadrement_date

def analyser_periode(connexion, bornes):
    """Calcule les indicateurs bruts de la table donne_dulcisia sur `bornes`."""
    if bornes is None:
        return None

    date_debut, date_fin = bornes
    if date_debut > date_fin:
        return None

    curseur_local = connexion.cursor()

    requete = """
        SELECT
            COUNT(*) AS nb_lignes,
            COUNT("glycemia(g/l)") AS nb_glycemies,
            AVG("glycemia(g/l)") AS glycemie_moyenne,
            SUM(carb) AS total_glucides,
            SUM(bolus) AS total_bolus,
            AVG("basal-rate (U/h)") AS total_basal
        FROM donne_dulcisia
        WHERE date BETWEEN ? AND ?
    """
    curseur_local.execute(requete, bornes)
    ligne = curseur_local.fetchone()
    if ligne is None:
        return None

    nb_lignes, nb_glycemies, glycemie_moy, total_glucides, total_bolus, total_basal = ligne
    if nb_lignes == 0:
        return None

    return {
        "debut": date_debut,
        "fin": date_fin,
        "nb_lignes": nb_lignes,
        "nb_glycemies": nb_glycemies,
        "glycemie_moyenne": round(glycemie_moy, 2) if glycemie_moy is not None else None,
        "total_glucides": round(total_glucides, 1) if total_glucides is not None else None,
        "total_bolus": round(total_bolus, 1) if total_bolus is not None else None,
        "total_basal": round(total_basal, 2) if total_basal is not None else None,
    }


def extraire_donnees_ratios(connexion, bornes):
    """Extrait les données SQL nécessaires à l'analyse des ratios sur `bornes`."""
    if bornes is None:
        return None

    date_debut, date_fin = bornes

    if date_debut is None or date_fin is None:
        return None

    if date_debut > date_fin:
        return None

    curseur_local = connexion.cursor()

    requete_jour = """
        SELECT date, COUNT(*) AS nb_lignes, COUNT("glycemia(g/l)") AS nb_glycemies, 
        AVG("glycemia(g/l)") AS glycemie_moyenne, SUM(carb) AS total_glucides, 
        SUM(bolus) AS total_bolus, AVG("basal-rate (U/h)") AS total_basal
        FROM donne_dulcisia
        WHERE date BETWEEN ? AND ?
        GROUP BY date
        ORDER BY date
    """
    resume_jours = []
    jours_propres = []

    lignes_jours = curseur_local.execute(requete_jour, (date_debut, date_fin)).fetchall()

    if lignes_jours is None or len(lignes_jours) == 0:
        return None

    for date_j, nb_lignes, nb_gly, gly_moy, glucides_j, bolus_j, basal_j in lignes_jours:
        jour_propre = (nb_gly >= 10) and (basal_j is not None)

        info_jour = {
            "date": date_j,
            "nb_lignes": nb_lignes,
            "nb_glycemies": nb_gly,
            "glycemie_moyenne": round(gly_moy, 2) if gly_moy is not None else None,
            "total_glucides": round(glucides_j, 1) if glucides_j is not None else 0.0,
            "total_bolus": round(bolus_j, 2) if bolus_j is not None else 0.0,
            "total_basal": round(basal_j, 2) if basal_j is not None else None,
            "jour_propre": jour_propre,
        }
        resume_jours.append(info_jour)

        if jour_propre == True:
            jours_propres.append(date_j)

    lignes_bolus = curseur_local.execute("SELECT date, time, \"glycemia(g/l)\", carb, bolus FROM donne_dulcisia " \
    "WHERE date BETWEEN ? AND ? AND carb IS NOT NULL and carb > 0 and bolus IS NOT NULL and bolus > 0 ORDER BY date, " \
    "time", (date_debut, date_fin)).fetchall()

    liste_bolus = []

    for date_b, heure_b, glycemia, carb, bolus in lignes_bolus:
        info_bolus = {
            "date": date_b,
            "time": heure_b,
            "glycemia": round(glycemia, 2) if glycemia is not None else None,
            "carb": round(carb, 1) if carb is not None else None,
            "bolus": round(bolus, 2) if bolus is not None else None,
        }
        liste_bolus.append(info_bolus)

    qualite = []
    if len(jours_propres) == 0:
        qualite.append("Aucun jour propre détecté (basal manquant ou glycémies insuffisantes).")
    elif len(jours_propres) < len(resume_jours):
        qualite.append(
            f"Seulement {len(jours_propres)}/{len(resume_jours)} jours exploitables pour le basal."
        )

    return {
        "debut": date_debut,
        "fin": date_fin,
        "jours_propres": jours_propres,
        "resume_jours": resume_jours,
        "bolus_repas": liste_bolus,
        "qualite": qualite,
    }

def verifier_base(connexion, bornes):
    """Vérifie rapidement l'état réel de la base (bornes globales et remplissage basal)."""
    curseur_local = connexion.cursor()
    min_date, max_date, total_lignes = curseur_local.execute(
        "SELECT MIN(date), MAX(date), COUNT(*) FROM donne_dulcisia"
    ).fetchone()
    print(f"Base globale -> min: {min_date}, max: {max_date}, lignes: {total_lignes}")

    if bornes is not None:
        date_debut, date_fin = bornes
        nb_basal_rate, nb_basal = curseur_local.execute(
            """
            SELECT COUNT("basal-rate (U/h)"), COUNT(basal)
            FROM donne_dulcisia
            WHERE date BETWEEN ? AND ?
            """,
            (date_debut, date_fin),
        ).fetchone()
        print(
            f"Période {date_debut}..{date_fin} -> "
            f"basal-rate (U/h) non NULL: {nb_basal_rate}, basal non NULL: {nb_basal}"
        )

def verifier_basal_global(connexion):
    """Vérifie si basal-rate (U/h) et basal sont renseignés sur toute la table."""
    curseur_local = connexion.cursor()
    nb_basal_rate, nb_basal, total_lignes = curseur_local.execute(
        """
        SELECT
            COUNT("basal-rate (U/h)"),
            COUNT(basal),
            COUNT(*)
        FROM donne_dulcisia
        """
    ).fetchone()
    print(
        f"Global ({total_lignes} lignes) -> "
        f"basal-rate (U/h) non NULL: {nb_basal_rate}, basal non NULL: {nb_basal}"
    )

try:
    create_database()
    jours = int(input("Entrez le nombre de jours à analyser "))
    bornes = calculer_borne(con, jours)
    verifier_base(con, bornes)
    verifier_basal_global(con)
    stats = analyser_periode(con, bornes)
    print("\n• Statistiques sur la période :", stats)


    donnees_ratios = extraire_donnees_ratios(con, bornes)
    print("Jours propres :", donnees_ratios["jours_propres"] if donnees_ratios else None)
    print("Alertes qualité :", donnees_ratios["qualite"] if donnees_ratios else None)
    print("Nb bolus repas :", len(donnees_ratios["bolus_repas"]) if donnees_ratios else 0)
finally:
    con.close()