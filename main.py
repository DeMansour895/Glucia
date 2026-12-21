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
        # Nettoyage optionnel réservé aux phases de test contrôlées
        if VIDER_TABLE:
            curseur.execute("DELETE FROM donne_dulcisia")

        # Lecture streaming ligne par ligne : évite de charger tout le CSV en mémoire d'un coup
        print(f"\n• Lecture de {fichier_csv} en cours...")
        with open(CHEMIN_CSV, mode="r", encoding="utf-8", newline="") as f:
            for ligne in csv.DictReader(f):
                # Tuple aligné sur les 27 colonnes de la requête INSERT
                valeurs = (
                    lire_colonne(ligne, "date", "texte"),
                    lire_colonne(ligne, "time", "texte"),
                    lire_colonne(ligne, "glycemia(g/l)", "float"),
                    lire_colonne(ligne, "post-prandial", "int"),
                    lire_colonne(ligne, "type-meal", "float"),
                    lire_colonne(ligne, "device", "texte"),
                    lire_colonne(ligne, "bolus", "float"),
                    lire_colonne(ligne, "bolus corr", "float"),
                    lire_colonne(ligne, "bolus auto", "float"),
                    lire_colonne(ligne, "basal", "float"),
                    lire_colonne(ligne, "basal-rate (U/h)", "float"),
                    lire_colonne(ligne, "pump-events", "texte"),
                    lire_colonne(ligne, "control-IQ", "texte"),
                    lire_colonne(ligne, "weight(kg)", "float"),
                    lire_colonne(ligne, "hba1c(%)", "float"),
                    lire_colonne(ligne, "ketones(mmol/l)", "float"),
                    lire_colonne(ligne, "bloodpressure systolic(mmHg)", "float"),
                    lire_colonne(ligne, "bloodpressure diastolic(mmHg)", "float"),
                    lire_colonne(ligne, "carb", "float"),
                    lire_colonne(ligne, "meal-list", "texte"),
                    lire_colonne(ligne, "meal-description", "texte"),
                    lire_colonne(ligne, "sport-duration", "float"),
                    lire_colonne(ligne, "sport-footstep", "int"),
                    lire_colonne(ligne, "sport-list", "texte"),
                    lire_colonne(ligne, "sport-description", "texte"),
                    lire_colonne(ligne, "context-list", "texte"),
                    lire_colonne(ligne, "context-description", "texte"),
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
        messagebox.showerror("Erreur", f"Erreur de base de données lors de l'import CSV !\n{e}")
        return
    except Exception as e:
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