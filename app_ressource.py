from pathlib import Path
import sqlite3
import csv
import customtkinter as ctk
from tkinter import messagebox

# COLOR
COLOR_ACCENT = "#37C3A4"
COLOR_ACCENT_HOVER = "#50E7C6"
COLOR_ACCENT_TEXT = "#8effe8"

COLOR_BG = "#000000"
COLOR_BG_CARD = "#25272d"
COLOR_BG_CARD_HIGH = "#3f434b"
COLOR_BG_CARD_HIGHEST = "#5e636d"

COLOR_TEXT_PRIMARY = "#F0F4F8"
COLOR_TEXT_SECONDARY = "#BDBDBD"

# FONT & SIZE
FONT = "DejaVu Sans"
FONT_BOLD = "DejaVu Sans Bold"
H1 = 24
H2 = 20
H3 = 18
P = 14
P_SMALL = 12

# CORNER RADIUS
CR_NORMAL = 8
CR_BIG = 16

# FUNCTION GLOBAL
def vider_fenetre(app):
    for widget in app.winfo_children():
        widget.destroy()

def fermer_app(app, con):
    if con:
        con.close()
    app.quit()