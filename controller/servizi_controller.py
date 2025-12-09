from model.servizio import Servizio

class ServiziController:
    def __init__(self, servizi, storage):
        self.servizi = servizi
        self.storage = storage

    # Lista servizi
    def lista_servizi(self):
        return self.servizi

    # Aggiungi servizio
    def aggiungi_servizio(self, nome, costo, numero_sedute, durata_minuti, descrizione=""):
        nuovo = Servizio(nome, costo, numero_sedute, durata_minuti, descrizione)
        self.servizi.append(nuovo)
        self.storage.salva("servizi.pkl", self.servizi)
        return nuovo

    # Modifica servizio
    def modifica_servizio(self, index, nuovo_servizio: dict):
        if index < 0 or index >= len(self.servizi):
            return False
        s = self.servizi[index]
        for key, value in nuovo_servizio.items():
            if hasattr(s, key):
                setattr(s, key, value)
        self.storage.salva("servizi.pkl", self.servizi)
        return True

    # Elimina servizio
    def elimina_servizio(self, index):
        if index < 0 or index >= len(self.servizi):
            return False
        self.servizi.pop(index)
        self.storage.salva("servizi.pkl", self.servizi)
        return True
