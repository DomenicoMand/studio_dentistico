from datetime import datetime, time, timedelta
from typing import List
from model.appuntamento import Appuntamento

class Agenda:
    def __init__(self):
        self.appuntamenti: List[Appuntamento] = []

        # Orari fissi dello studio
        self.orari_apertura = [
            (time(9, 0), time(13, 0)),
            (time(15, 0), time(19, 0))
        ]
        self.giorni_apertura = [0, 1, 2, 3, 4]  # Lun-Ven (0=lunedì)

    # --------------------------
    # Metodi principali
    # --------------------------
    def aggiungi_appuntamento(self, appuntamento: Appuntamento) -> bool:
        """Controlla che l'appuntamento sia valido e non sovrapposto, ma non lo aggiunge."""
        if not self._verifica_orario(appuntamento):
            return False
        if self._sovrapposizione(appuntamento):
            return False
        return True

    def disdici_appuntamento(self, appuntamento: Appuntamento, richiesta_disdetta: datetime):
        appuntamento.annulla(richiesta_disdetta)

    # --------------------------
    # Metodi privati (regole)
    # --------------------------
    def _verifica_orario(self, appuntamento: Appuntamento) -> bool:
        """Controlla che l'appuntamento sia in un giorno/orario valido."""
        giorno_sett = appuntamento.data_ora.weekday()
        if giorno_sett not in self.giorni_apertura:
            return False

        ora_inizio = appuntamento.data_ora.time()
        ora_fine = appuntamento.orario_fine().time()

        # Verifica slot (mattina o pomeriggio)
        for inizio, fine in self.orari_apertura:
            if inizio <= ora_inizio < fine and inizio < ora_fine <= fine:
                return True
        return False

    def _sovrapposizione(self, nuovo: Appuntamento, ignorare: Appuntamento = None) -> bool:
        """Verifica se l'appuntamento si sovrappone a uno già esistente, ignorando opzionalmente uno specifico."""
        for esistente in self.appuntamenti:
            if esistente.stato in ["programmato", "in_corso"]:
                if ignorare and esistente == ignorare:
                    continue
                if (nuovo.data_ora < esistente.orario_fine() and
                        nuovo.orario_fine() > esistente.data_ora):
                    return True
        return False

