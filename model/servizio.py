class Servizio:
    def __init__(
        self,
        nome: str,
        costo: float,
        numero_sedute: int,
        durata_minuti: int,
        descrizione: str = ""
    ):
        self.nome = nome
        self.costo = costo
        self.numero_sedute = numero_sedute
        self.durata_minuti = durata_minuti
        self.descrizione = descrizione

    def __str__(self):
        return f"{self.nome} - {self.costo:.2f} € ({self.numero_sedute} sedute)"
