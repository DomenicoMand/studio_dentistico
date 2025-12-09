from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QListWidget,
    QPushButton, QFormLayout, QLineEdit, QSpinBox,
    QDoubleSpinBox, QTextEdit, QMessageBox
)

class ServiziView(QWidget):
    def __init__(self, controller_servizi):
        super().__init__()
        self.controller = controller_servizi
        self.servizio_selezionato_index = None

        layout = QVBoxLayout()

        # Lista servizi
        self.lista_servizi = QListWidget()
        self.lista_servizi.itemSelectionChanged.connect(self.seleziona_servizio)
        layout.addWidget(self.lista_servizi)

        # Form inserimento/modifica
        form = QFormLayout()
        self.input_nome = QLineEdit()
        self.input_costo = QDoubleSpinBox()
        self.input_costo.setMaximum(100000)
        self.input_num_sedute = QSpinBox()
        self.input_num_sedute.setMaximum(100)
        self.input_durata = QSpinBox()
        self.input_durata.setMaximum(600)
        self.input_descrizione = QTextEdit()

        form.addRow("Nome:", self.input_nome)
        form.addRow("Costo (€):", self.input_costo)
        form.addRow("Numero sedute:", self.input_num_sedute)
        form.addRow("Durata (minuti):", self.input_durata)
        form.addRow("Descrizione:", self.input_descrizione)
        layout.addLayout(form)

        # Bottoni
        btn_layout = QHBoxLayout()
        btn_aggiungi = QPushButton("Aggiungi")
        btn_aggiungi.clicked.connect(self.aggiungi_servizio)
        btn_modifica = QPushButton("Modifica")
        btn_modifica.clicked.connect(self.modifica_servizio)
        btn_rimuovi = QPushButton("Elimina")
        btn_rimuovi.clicked.connect(self.elimina_servizio)
        btn_layout.addWidget(btn_aggiungi)
        btn_layout.addWidget(btn_modifica)
        btn_layout.addWidget(btn_rimuovi)
        layout.addLayout(btn_layout)

        self.setLayout(layout)
        self.aggiorna_lista()

    # -----------------------------
    # Aggiornamento lista
    # -----------------------------
    def aggiorna_lista(self):
        self.lista_servizi.clear()
        for s in self.controller.lista_servizi():
            self.lista_servizi.addItem(f"{s.nome} - {s.costo:.2f} € ({s.numero_sedute} sedute, {s.durata_minuti} min)")

    # -----------------------------
    # Selezione servizio
    # -----------------------------
    def seleziona_servizio(self):
        index = self.lista_servizi.currentRow()
        servizi = self.controller.lista_servizi()
        if index < 0 or index >= len(servizi):
            self.servizio_selezionato_index = None
            return
        self.servizio_selezionato_index = index
        s = servizi[index]
        self.input_nome.setText(s.nome)
        self.input_costo.setValue(s.costo)
        self.input_num_sedute.setValue(s.numero_sedute)
        self.input_durata.setValue(s.durata_minuti)
        self.input_descrizione.setPlainText(s.descrizione)

    # -----------------------------
    # Operazioni sui servizi
    # -----------------------------
    def aggiungi_servizio(self):
        nome = self.input_nome.text()
        costo = self.input_costo.value()
        num_sedute = self.input_num_sedute.value()
        durata = self.input_durata.value()
        descr = self.input_descrizione.toPlainText()
        if not nome:
            QMessageBox.warning(self, "Errore", "Inserisci un nome per il servizio")
            return
        self.controller.aggiungi_servizio(nome, costo, num_sedute, durata, descr)
        self.aggiorna_lista()
        QMessageBox.information(self, "Successo", "Servizio aggiunto!")

    def modifica_servizio(self):
        if self.servizio_selezionato_index is None:
            QMessageBox.warning(self, "Errore", "Seleziona un servizio dalla lista")
            return
        nuovi_dati = {
            "nome": self.input_nome.text(),
            "costo": self.input_costo.value(),
            "numero_sedute": self.input_num_sedute.value(),
            "durata_minuti": self.input_durata.value(),
            "descrizione": self.input_descrizione.toPlainText()
        }
        if self.controller.modifica_servizio(self.servizio_selezionato_index, nuovi_dati):
            self.aggiorna_lista()
            QMessageBox.information(self, "Successo", "Servizio modificato!")

    def elimina_servizio(self):
        if self.servizio_selezionato_index is None:
            QMessageBox.warning(self, "Errore", "Seleziona un servizio dalla lista")
            return
        conferma = QMessageBox.question(
            self, "Conferma eliminazione",
            "Sei sicuro di voler eliminare questo servizio?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if conferma == QMessageBox.StandardButton.Yes:
            if self.controller.elimina_servizio(self.servizio_selezionato_index):
                self.servizio_selezionato_index = None
                self.aggiorna_lista()
                self.input_nome.clear()
                self.input_costo.setValue(0)
                self.input_num_sedute.setValue(0)
                self.input_durata.setValue(0)
                self.input_descrizione.clear()
                QMessageBox.information(self, "Successo", "Servizio eliminato!")
