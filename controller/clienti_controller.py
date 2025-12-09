from model.cliente import Cliente

class ClientiController:
    def __init__(self, clienti, storage):
        self.clienti = clienti
        self.storage = storage

    def aggiungi_cliente(self, nome, cognome, codice_fiscale,
                         data_nascita, luogo_nascita, telefono, email, cartella_clinica=""):
        cliente = Cliente(nome, cognome, codice_fiscale,
                          data_nascita, luogo_nascita, telefono, email, cartella_clinica)
        self.clienti.append(cliente)
        self.storage.salva("clienti.pkl", self.clienti)
        return cliente

    def modifica_cliente(self, codice_fiscale, nuovi_dati: dict):
        cliente = self.trova_cliente(codice_fiscale)
        if cliente:
            for chiave, valore in nuovi_dati.items():
                if hasattr(cliente, chiave):
                    setattr(cliente, chiave, valore)
            self.storage.salva("clienti.pkl", self.clienti)
            return True
        return False

    def elimina_cliente(self, codice_fiscale):
        self.clienti = [c for c in self.clienti if c.codice_fiscale != codice_fiscale]
        self.storage.salva("clienti.pkl", self.clienti)

    def lista_clienti(self):
        return self.clienti

    def trova_cliente(self, codice_fiscale):
        for cliente in self.clienti:
            if cliente.codice_fiscale == codice_fiscale:
                return cliente
        return None
