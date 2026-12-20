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
    