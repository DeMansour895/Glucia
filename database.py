from app_ressource import *

try:
    con = sqlite3.connect("glucia.db")
    curseur = con.cursor()
except sqlite3.Error as e:
    print("Erreur de connexion à la base de données !", e)
except Exception as e:
    print("Une erreur inattendue s'est produite, réessaye !", e)

def create_database():
    try:
        curseur.execute("""CREATE TABLE IF NOT EXISTS donne_dulcisia (
            date TEXT,
            time TEXT,
            "glycemia(g/l)" REAL,
            "post-prandial" INTEGER,
            "type meal" REAL,
            device TEXT,
            bolus REAL,
            "bolus corr" REAL,
            "bolus auto" REAL,
            basal REAL,
            "basal rate (U/h)" REAL,
            "pump events" TEXT,
            "control IQ" TEXT,
            "weight(kg)" REAL,
            "hba1c(%)" REAL,
            "ketones(mmol/l)" REAL,
            "bloodpressure systolic(mmHg)" REAL,
            "bloodpressure diastolic(mmHg)" REAL,
            carb REAL,
            "meal list" TEXT,
            "meal description" TEXT,
            "sport duration" REAL,
            "sport footstep" INTEGER,
            "sport list" TEXT,
            "sport description" TEXT,
            "context list" TEXT,
            "context description" TEXT
        );""")
        
        con.commit() # on valide les requetes sql qu'on a faites
    except sqlite3.Error as e:
        print("Erreur de base de données lors de la création de la base de données !", e)
    except Exception as e:
        print("Une erreur inattendue s'est produite, réessaye !", e)

    finally:
        con.close() # on ferme la connexion à la bdd