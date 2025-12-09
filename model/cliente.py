from typing import List
from model.appuntamento import Appuntamento

class Cliente:
    def __init__(
        self,
        nome: str,
        cognome: str,
        codice_fiscale: str,
        data_nascita: str,
        luogo_nascita: str,
        telefono: float,
        email: str,
        cartella_clinica: str = ""
    ):
        self.nome = nome
        self.cognome = cognome
        self.codice_fiscale = codice_fiscale
        self.data_nascita = data_nascita
        self.luogo_nascita = luogo_nascita
        self.telefono = telefono
        self.email = email
        self.cartella_clinica = cartella_clinica

        # Appuntamenti associati
        self.appuntamenti: List[Appuntamento] = []

        # Penale (es. per disdette tardive)
        self.penale = 0.0

    # -------------------------
    # Metodi di utilità
    # -------------------------
    def aggiungi_appuntamento(self, appuntamento: Appuntamento):
        self.appuntamenti.append(appuntamento)

    def applica_penale(self, importo: float = 20.0):
        self.penale += importo

    def __str__(self):
        return f"{self.nome} {self.cognome} - CF: {self.codice_fiscale}"