from datetime import datetime
from model.appuntamento import Appuntamento

class Pagamento:
    def __init__(self, appuntamento: Appuntamento):
        self.cliente_id = appuntamento.cliente_id
        self.servizio_nome = appuntamento.servizio.nome
        self.data = appuntamento.data_ora

        # Calcolo importo e stato iniziale
        if appuntamento.stato == "disdetto":
            if appuntamento.penale > 0:
                # disdetto in ritardo → penale da pagare
                self.costo_servizio = 0.0
                self.penale = 20.0
                self.stato = "sospeso"
            else:
                # disdetto in tempo → nessun costo
                self.costo_servizio = 0.0
                self.penale = 0.0
                self.stato = "annullato"
        else:
            # appuntamento programmato → da saldare servizio
            self.costo_servizio = appuntamento.servizio.costo
            self.penale = 0.0
            self.stato = "sospeso"

    def totale_da_pagare(self) -> float:
        return self.costo_servizio + self.penale

    def paga(self):
        if self.stato == "sospeso":
            print(f"Pagamento confermato per {self.cliente_id}")
            self.stato = "confermato"

    def __str__(self):
        return (
            f"Cliente: {self.cliente_id} | Servizio: {self.servizio_nome} | "
            f"Totale: {self.totale_da_pagare():.2f} € | Stato: {self.stato}"
        )
