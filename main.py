from app_ressource import *
from database import con, create_database

if __name__ == "__main__":
    ctk.set_appearance_mode("Dark")
    app = ctk.CTk(fg_color=COLOR_BG)
    app.geometry("1050x600")
    app.title("Glucia")

    create_database()

    app.protocol("WM_DELETE_WINDOW", lambda: fermer_app(app, con))
    app.bind("<Control-w>", lambda event: fermer_app(app, con)) # event c'est pour recup l'event du clavier
    app.after(450, lambda: app.state("zoomed"))
    app.bind("<Escape>", lambda event: app.state("normal"))
    app.mainloop()