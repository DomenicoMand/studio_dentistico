from dati_manager.storage import StorageManager
from controller.clienti_controller import ClientiController
from controller.appuntamenti_controller import AppuntamentiController
from controller.pagamenti_controller import PagamentiController
from controller.servizi_controller import ServiziController
from model.servizio import Servizio

class ControllerPrincipale:
    def __init__(self):
        # Inizializza storage
        self.storage = StorageManager()

        # Carica dati
        self.clienti = self.storage.carica("clienti.pkl", default=[])
        self.appuntamenti = self.storage.carica("appuntamenti.pkl", default=[])
        self.pagamenti = self.storage.carica("pagamenti.pkl", default=[])
        self.servizi = self.storage.carica("servizi.pkl", default=[
            Servizio("Ortodonzia fissa", 1200, 3, 90, "Implantologia dentale fissa"),
            Servizio("Ortodonzia mobile", 900, 2, 60, "Implantologia dentale mobile"),
            Servizio("Igiene orale", 80, 1, 45, "Pulizia dentale completa"),
            Servizio("Cura caria", 150, 1, 60, "Trattamento carie dentale"),
            Servizio("Visita di controllo", 50, 1, 30, "Controllo periodico"),
            Servizio("Sbiancamento", 200, 1, 60, "Sbiancamento dentale estetico")
        ])

        # Inizializza controller pagamenti prima
        self.pagamenti_controller = PagamentiController(self.pagamenti, self.storage)

        # Inizializza controller secondari
        self.clienti_controller = ClientiController(self.clienti, self.storage)
        self.servizi_controller = ServiziController(self.servizi, self.storage)
        self.appuntamenti_controller = AppuntamentiController(
            self.appuntamenti,
            self.storage,
            self.pagamenti_controller
        )

    # --------------------------
    # Metodi principali
    # --------------------------
    def avvia_applicazione(self):
        print("Applicazione Studio Dentistico avviata!")
        print("Clienti caricati:", len(self.clienti))
        print("Appuntamenti caricati:", len(self.appuntamenti))
        print("Pagamenti caricati:", len(self.pagamenti))

    def apri_sezione_clienti(self):
        return self.clienti_controller

    def apri_sezione_appuntamenti(self):
        return self.appuntamenti_controller

    def apri_sezione_servizi(self):
        return self.servizi_controller

    def apri_sezione_pagamenti(self):
        return self.pagamenti_controller

    def lista_servizi(self):
        return self.servizi

    def salva_dati(self):
        """Salva i dati aggiornati su file pickle."""
        self.storage.salva("clienti.pkl", self.clienti)
        self.storage.salva("appuntamenti.pkl", self.appuntamenti)
        self.storage.salva("pagamenti.pkl", self.pagamenti)
        self.storage.salva("servizi.pkl", self.servizi)
        print(" Dati salvati correttamente.")
