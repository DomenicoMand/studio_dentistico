from datetime import datetime, timedelta
from model.servizio import Servizio

class Appuntamento:
    def __init__(
        self,
        cliente_id: str,           # codice fiscale cliente (o id DB)
        servizio: Servizio,
        data_ora: datetime
    ):
        self.cliente_id = cliente_id
        self.servizio = servizio
        self.data_ora = data_ora
        self.durata = timedelta(minutes=servizio.durata_minuti)

        # Stato dell'appuntamento
        # programmato = futuro confermato
        # in_corso = durante la seduta
        # completato = terminato
        # disdetto = cancellato dal cliente
        self.stato = "programmato"

        # Penale eventuale
        self.penale = 0.0

    def termina(self):
        """Segna l'appuntamento come completato."""
        self.stato = "completato"

    def annulla(self, richiesta_disdetta: datetime):
        """Gestisce annullamento, con eventuale penale se < 24h."""
        delta = self.data_ora - richiesta_disdetta
        if delta < timedelta(hours=24):
            self.penale = 20.0
        self.stato = "disdetto"

    def orario_fine(self) -> datetime:
        return self.data_ora + self.durata

    def __str__(self):
        return f"{self.servizio.nome} per {self.cliente_id} alle {self.data_ora.strftime('%d/%m/%Y %H:%M')} ({self.stato})"
