from datetime import datetime, timedelta
from typing import List
from model.appuntamento import Appuntamento
from PyQt6.QtCore import QObject, pyqtSignal
from model.agenda import Agenda

class AppuntamentiController(QObject):
    appuntamenti_aggiornati = pyqtSignal()

    def __init__(self, appuntamenti, storage, pagamenti_controller):
        super().__init__()
        self.appuntamenti = appuntamenti
        self.storage = storage
        self.agenda = Agenda()
        self.controller_pagamenti = pagamenti_controller

        # Carico gli appuntamenti già esistenti nell'agenda
        self.agenda.appuntamenti = self.appuntamenti

    # -----------------------------
    # Creazione e gestione appuntamenti
    # -----------------------------
    def prenota_appuntamento(self, cliente_id, servizio, data_ora: datetime):
        # Controllo giorno passato
        if data_ora < datetime.now():
            return None  # Non permette prenotazioni in passato
        nuovo = Appuntamento(cliente_id, servizio, data_ora)
        if self.agenda.aggiungi_appuntamento(nuovo):
            self.appuntamenti.append(nuovo)
            self.storage.salva("appuntamenti.pkl", self.appuntamenti)
            self.controller_pagamenti.crea_pagamento(nuovo)
            return nuovo
        return None  # slot non disponibile

    from datetime import timedelta

    def disdici_appuntamento(self, appuntamento, richiesta_disdetta: datetime):
        # Controllo tempo mancante
        if appuntamento.data_ora - richiesta_disdetta < timedelta(hours=24):
            appuntamento.penale = 20.0
        else:
            appuntamento.penale = 0.0

        # Cambia stato dell’appuntamento
        appuntamento.stato = "disdetto"

        # Aggiorna anche nell’agenda
        self.agenda.disdici_appuntamento(appuntamento, richiesta_disdetta)

        # Aggiorna pagamento (in base alla penale e nuovo stato)
        self.controller_pagamenti.aggiorna_pagamento(appuntamento)

        # Salva modifiche
        self.storage.salva("appuntamenti.pkl", self.appuntamenti)

        # Notifica le view
        self.appuntamenti_aggiornati.emit()

        return appuntamento.penale

    def completa_appuntamento(self, appuntamento):
        if appuntamento.stato != "programmato":
            return False
        appuntamento.stato = "completato"
        self.storage.salva("appuntamenti.pkl", self.appuntamenti)
        self.appuntamenti_aggiornati.emit()
        return True

    # -----------------------------
    # Modifica appuntamento
    # -----------------------------
    def modifica_appuntamento(self, appuntamento, nuovo_servizio=None, nuova_data_ora=None):
        if appuntamento.stato != "programmato":
            return False, "Non è possibile modificare questo appuntamento."

        servizio_orig = appuntamento.servizio
        data_ora_orig = appuntamento.data_ora
        durata_orig = appuntamento.durata

        if nuovo_servizio:
            appuntamento.servizio = nuovo_servizio
            appuntamento.durata = timedelta(minutes=nuovo_servizio.durata_minuti)
        if nuova_data_ora:
            appuntamento.data_ora = nuova_data_ora

        if not self.agenda._verifica_orario(appuntamento) or \
           self.agenda._sovrapposizione(appuntamento, ignorare=appuntamento):
            appuntamento.servizio = servizio_orig
            appuntamento.data_ora = data_ora_orig
            appuntamento.durata = durata_orig
            return False, "Lo slot selezionato non è disponibile."

        self.storage.salva("appuntamenti.pkl", self.appuntamenti)
        self.controller_pagamenti.aggiorna_pagamento(appuntamento)
        # Notifica le view
        self.appuntamenti_aggiornati.emit()
        return True, "Appuntamento modificato con successo."

    # -----------------------------
    # Eliminazione appuntamento
    # -----------------------------
    def elimina_appuntamento(self, appuntamento):
        if appuntamento in self.appuntamenti:
            # Rimuove pagamento collegato
            self.controller_pagamenti.elimina_pagamento(appuntamento)

            # Rimuove appuntamento dall'agenda e dalla lista
            self.appuntamenti.remove(appuntamento)
            if appuntamento in self.agenda.appuntamenti:
                self.agenda.appuntamenti.remove(appuntamento)
                # Salva modifiche
                self.storage.salva("appuntamenti.pkl", self.appuntamenti)
                # Notifica le view
                self.appuntamenti_aggiornati.emit()
            return True
        return False

    def lista_appuntamenti_giornalieri(self, giorno: datetime):
        """Restituisce solo gli appuntamenti del giorno selezionato."""
        return [
            a for a in self.appuntamenti
            if a.data_ora.date() == giorno.date()
        ]

    # -----------------------------
    # Utility
    # -----------------------------
    def lista_appuntamenti(self):
        return self.appuntamenti

    def appuntamenti_cliente(self, cliente_id):
        return [a for a in self.appuntamenti if a.cliente_id == cliente_id]

    def slot_disponibili(
        self,
        giorno: datetime,
        durata_minuti: int = 30,
        passo_minuti: int = 30
    ):
        slot_liberi = []

        for inizio, fine in self.agenda.orari_apertura:
            ora_corrente = datetime.combine(giorno.date(), inizio)
            ora_fine_fascia = datetime.combine(giorno.date(), fine)

            while ora_corrente + timedelta(minutes=durata_minuti) <= ora_fine_fascia:
                start = ora_corrente
                end = start + timedelta(minutes=durata_minuti)

                sovrappone = False
                for es in self.appuntamenti:
                    if es.stato in ("programmato", "in_corso"):
                        if start < es.orario_fine() and end > es.data_ora:
                            sovrappone = True
                            break

                if not sovrappone:
                    slot_liberi.append(start)

                ora_corrente += timedelta(minutes=passo_minuti)

        return slot_liberi
