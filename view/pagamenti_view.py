from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QPushButton, QListWidget,
    QMessageBox, QHBoxLayout, QCalendarWidget
)
class PagamentiView(QWidget):
    def __init__(self, controller_pagamenti, controller_clienti):
        super().__init__()
        self.controller_pagamenti = controller_pagamenti
        self.controller_clienti = controller_clienti

        layout = QVBoxLayout(self)

        # Calendario per selezionare giorno
        self.calendario = QCalendarWidget()
        self.calendario.setGridVisible(True)
        self.calendario.selectionChanged.connect(self.aggiorna_lista)
        layout.addWidget(self.calendario)

        # Lista pagamenti correnti
        self.lista_pagamenti = QListWidget()
        layout.addWidget(QLabel("Pagamenti"))
        layout.addWidget(self.lista_pagamenti)

        # Bottoni gestione
        btn_layout = QHBoxLayout()
        self.btn_paga = QPushButton("Paga")
        self.btn_paga.clicked.connect(self.paga_pagamento)
        btn_layout.addWidget(self.btn_paga)

        self.btn_chiusura = QPushButton("Chiusura giornata")
        self.btn_chiusura.clicked.connect(self.chiusura_giornata)
        btn_layout.addWidget(self.btn_chiusura)

        layout.addLayout(btn_layout)

        # Lista storico pagamenti
        self.lista_storico = QListWidget()
        layout.addWidget(QLabel("Storico pagamenti"))
        layout.addWidget(self.lista_storico)

        self.pagamento_selezionato = None

        #Collegamento segnale → aggiorna lista quando cambia un pagamento
        self.controller_pagamenti.pagamenti_aggiornati.connect(self.aggiorna_lista)

        # Carica iniziali
        self.aggiorna_lista()
        self.aggiorna_storico()

    def aggiorna_lista(self):
        """Mostra i pagamenti filtrati per la data selezionata sul calendario."""
        self.lista_pagamenti.clear()
        data_scelta = self.calendario.selectedDate().toPyDate()


        for p in self.controller_pagamenti.lista_pagamenti():
            if p.data.date() == data_scelta:
                cliente = self.controller_clienti.trova_cliente(p.cliente_id)
                cliente_text = f"{cliente.nome} {cliente.cognome}" if cliente else f"Cliente ID {p.cliente_id}"

                if p.stato == "annullato":
                    testo = f"{cliente_text} - {p.servizio_nome} | Annullato"
                else:
                    testo = (
                        f"{cliente_text} - {p.servizio_nome} | "
                        f"Totale: {p.totale_da_pagare():.2f} € | Stato: {p.stato}"
                    )
                self.lista_pagamenti.addItem(testo)

    def aggiorna_storico(self):
        """Mostra i pagamenti storici."""
        self.lista_storico.clear()
        for p in self.controller_pagamenti.lista_storico():
            cliente = self.controller_clienti.trova_cliente(p.cliente_id)
            cliente_text = f"{cliente.nome} {cliente.cognome}" if cliente else f"Cliente ID {p.cliente_id}"

            self.lista_storico.addItem(
                f"{cliente_text} - {p.servizio_nome} | Totale: {p.totale_da_pagare():.2f} € | Stato: {p.stato}"
            )

    def paga_pagamento(self):
        items = self.lista_pagamenti.selectedItems()
        if not items:
            QMessageBox.warning(self, "Errore", "Seleziona un pagamento dalla lista.")
            return

        index = self.lista_pagamenti.currentRow()
        pagamento = self.controller_pagamenti.lista_pagamenti()[index]
        self.controller_pagamenti.paga(pagamento)
        QMessageBox.information(self, "Successo", "Pagamento effettuato!")
        self.aggiorna_lista()
        self.aggiorna_storico()

    def chiusura_giornata(self):
        self.controller_pagamenti.chiusura_giornata()
        QMessageBox.information(self, "Chiusura", "Chiusura giornata completata.")
        self.aggiorna_lista()
        self.aggiorna_storico()
