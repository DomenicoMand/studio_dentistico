# controller/pagamenti_controller.py
from PyQt6.QtCore import QObject, pyqtSignal
from model.pagamento import Pagamento

class PagamentiController(QObject):
    # Segnale emesso ogni volta che i pagamenti cambiano
    pagamenti_aggiornati = pyqtSignal()

    def __init__(self, pagamenti, storage, storico=None):
        super().__init__()
        self.pagamenti = pagamenti
        self.storage = storage
        self.storico = storico if storico is not None else self.storage.carica("storico_pagamenti.pkl") or []

    # -----------------------
    # CREAZIONE / AGGIORNAMENTO
    # -----------------------
    def crea_pagamento(self, appuntamento, solo_penale=False):
        """Crea un nuovo pagamento in sospeso collegato a un appuntamento."""
        pagamento = Pagamento(appuntamento)
        if solo_penale:
            pagamento.costo_servizio = 0.0  # ignora il costo del servizio
        self.pagamenti.append(pagamento)
        self.salva()
        self.pagamenti_aggiornati.emit()  # aggiorna automaticamente la view
        return pagamento

    def aggiorna_pagamento(self, appuntamento):
        """Trova e aggiorna il pagamento legato a un appuntamento (es. cambio servizio/disdetta)."""
        pagamento = self._trova_pagamento(appuntamento)
        if pagamento:
            nuovo_pagamento = Pagamento(appuntamento)
            pagamento.costo_servizio = nuovo_pagamento.costo_servizio
            pagamento.penale = nuovo_pagamento.penale
            pagamento.stato = nuovo_pagamento.stato
            pagamento.servizio_nome = nuovo_pagamento.servizio_nome
            self.salva()
            self.pagamenti_aggiornati.emit()
            return pagamento
        else:
            # se non esiste ancora viene creato
            return self.crea_pagamento(appuntamento)

    def _trova_pagamento(self, appuntamento):
        """Trova un pagamento esistente dato un appuntamento."""
        for p in self.pagamenti:
            if (
                p.cliente_id == appuntamento.cliente_id and
                p.servizio_nome == appuntamento.servizio.nome and
                p.data.date() == appuntamento.data_ora.date()
            ):
                return p
        return None

    # -----------------------
    # ELIMINAZIONE DI UN PAGAMENTO QUANDO SI ELIMINA UN APPUNTAMENTO
    # -----------------------
    def elimina_pagamento(self, appuntamento):
        """Elimina il pagamento associato a un appuntamento."""
        pagamento = self._trova_pagamento(appuntamento)
        if pagamento:
            self.pagamenti.remove(pagamento)
            self.salva()
            self.pagamenti_aggiornati.emit()
            return True
        return False


    # -----------------------
    # AZIONI
    # -----------------------
    def paga(self, pagamento):
        print(f"Stato prima: {pagamento.stato}")
        pagamento.paga()
        print(f"Stato dopo: {pagamento.stato}")
        self.salva()
        self.pagamenti_aggiornati.emit()

    def chiusura_giornata(self):
        """Sposta i pagamenti confermati o annullati nello storico, elimina i sospesi."""
        nuovi_pagamenti = []
        for p in self.pagamenti:
            if p.stato in ("confermato", "annullato"):
                self.storico.append(p)
            else:
                # sospesi restano in lista, oppure li eliminiamo a seconda della logica
                pass
        self.pagamenti = nuovi_pagamenti
        self.salva()
        self.pagamenti_aggiornati.emit()  # aggiorna view


    # -----------------------
    # UTILITY
    # -----------------------
    def lista_pagamenti(self):
        return self.pagamenti

    def lista_storico(self):
        return self.storico

    def salva(self):
        self.storage.salva("pagamenti.pkl", self.pagamenti)
        self.storage.salva("storico_pagamenti.pkl", self.storico)
