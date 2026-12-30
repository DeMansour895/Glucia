from app_ressource import *

DOSSIER_DB = Path(__file__).resolve().parent
CHEMIN_DB = DOSSIER_DB / "glucia.db"

con = None
curseur = None

try:
    con = sqlite3.connect(CHEMIN_DB)
    curseur = con.cursor()
except sqlite3.Error as e:
    messagebox.showerror("Erreur", f"Erreur de connexion à la base de données !\n{e}")
except Exception as e:
    messagebox.showerror("Erreur", f"Une erreur inattendue s'est produite, réessaye !\n{e}")

def create_database():
    if con is None or curseur is None:
        messagebox.showerror("Erreur", "Connexion à la base de données indisponible.")
        return

    try:
        curseur.execute("""CREATE TABLE IF NOT EXISTS donne_dulcisia (
            "id" INTEGER PRIMARY KEY AUTOINCREMENT,
            "date" TEXT,
            "time" TEXT,
            "glycemia(g/l)" REAL,
            "post-prandial" INTEGER,
            "type-meal" REAL,
            "device" TEXT,
            "bolus" REAL,
            "bolus corr" REAL,
            "bolus auto" REAL,
            "basal" REAL,
            "basal-rate (U/h)" REAL,
            "pump-events" TEXT,
            "control-IQ" TEXT,
            "weight(kg)" REAL,
            "hba1c(%)" REAL,
            "ketones(mmol/l)" REAL,
            "bloodpressure systolic(mmHg)" REAL,
            "bloodpressure diastolic(mmHg)" REAL,
            "carb" REAL,
            "meal-list" TEXT,
            "meal-description" TEXT,
            "sport-duration" REAL,
            "sport-footstep" INTEGER,
            "sport-list" TEXT,
            "sport-description" TEXT,
            "context-list" TEXT,
            "context-description" TEXT
        );""")

        con.commit()
    except sqlite3.Error as e:
        messagebox.showerror("Erreur", f"Erreur de base de données lors de la création de la base de données !\n{e}")
        return
    except Exception as e:
        messagebox.showerror("Erreur", f"Une erreur inattendue s'est produite, réessaye !\n{e}")
        return