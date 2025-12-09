from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QFormLayout, QLabel, QComboBox,
    QPushButton, QDateEdit, QListWidget, QMessageBox, QListWidgetItem,
)
from PyQt6.QtCore import QDate, Qt
from datetime import datetime

class AppuntamentiView(QWidget):
    def __init__(self, controller_appuntamenti, controller_clienti, controller_pagamenti, servizi_controller):
        super().__init__()
        self.controller_appuntamenti = controller_appuntamenti
        self.controller_clienti = controller_clienti
        self.controller_pagamenti = controller_pagamenti
        self.servizi_controller = servizi_controller
        self.appuntamento_selezionato = None

        layout = QVBoxLayout()

        # Lista appuntamenti
        self.lista_appuntamenti = QListWidget()
        self.lista_appuntamenti.itemSelectionChanged.connect(self.seleziona_appuntamento)
        layout.addWidget(QLabel("Appuntamenti"))
        layout.addWidget(self.lista_appuntamenti)

        # calendario per la visualizzazione degli appuntamenti giornalieri
        self.input_data_visualizza = QDateEdit()
        self.input_data_visualizza.setCalendarPopup(True)
        self.input_data_visualizza.setDate(QDate.currentDate())
        self.input_data_visualizza.dateChanged.connect(self.aggiorna_lista)
        layout.addWidget(QLabel("Seleziona data:"))
        layout.addWidget(self.input_data_visualizza)

        # Form inserimento/modifica
        form = QFormLayout()
        self.input_cliente = QComboBox()
        form.addRow("Cliente:", self.input_cliente)

        self.input_servizio = QComboBox()
        self.input_servizio.addItems([s.nome for s in self.servizi_controller.lista_servizi()])
        self.input_servizio.currentTextChanged.connect(self.aggiorna_orari)
        form.addRow("Servizio:", self.input_servizio)

        self.input_data = QDateEdit()
        self.input_data.setCalendarPopup(True)
        self.input_data.setDate(QDate.currentDate())
        self.input_data.dateChanged.connect(self.aggiorna_orari)
        form.addRow("Data:", self.input_data)

        self.input_ora = QComboBox()
        form.addRow("Ora:", self.input_ora)

        layout.addLayout(form)

        # Bottoni
        self.btn_prenota = QPushButton("Prenota")
        self.btn_prenota.clicked.connect(self.prenota_appuntamento)
        self.btn_modifica = QPushButton("Modifica")
        self.btn_modifica.clicked.connect(self.modifica_appuntamento)
        self.btn_disdici = QPushButton("Disdici")
        self.btn_disdici.clicked.connect(self.disdici_appuntamento)
        self.btn_completa = QPushButton("Completa")
        self.btn_completa.clicked.connect(self.completa_appuntamento)
        self.btn_elimina = QPushButton("Elimina")
        self.btn_elimina.clicked.connect(self.elimina_appuntamento)

        layout.addWidget(self.btn_prenota)
        layout.addWidget(self.btn_modifica)
        layout.addWidget(self.btn_disdici)
        layout.addWidget(self.btn_completa)
        layout.addWidget(self.btn_elimina)

        self.setLayout(layout)

        # Inizializza combo e lista
        self.aggiorna_clienti_combobox()
        self.aggiorna_lista()

    # -----------------------------
    # Aggiornamento interfaccia
    # -----------------------------
    def aggiorna_clienti_combobox(self):
        self.input_cliente.clear()
        self.input_cliente.addItems([
            f"{c.nome} {c.cognome} ({c.codice_fiscale})"
            for c in self.controller_clienti.lista_clienti()
        ])

    def aggiorna_orari(self):
        self.input_ora.clear()
        servizio_nome = self.input_servizio.currentText()
        servizio = next((s for s in self.servizi_controller.lista_servizi() if s.nome == servizio_nome), None)
        if not servizio:
            return
        data = self.input_data.date().toPyDate()
        slot_disponibili = self.controller_appuntamenti.slot_disponibili(
            datetime.combine(data, datetime.min.time()),
            durata_minuti=servizio.durata_minuti,
            passo_minuti=30
        )
        for slot in slot_disponibili:
            self.input_ora.addItem(slot.strftime("%H:%M"))

    def aggiorna_lista(self):
        """Visualizza solo gli appuntamenti del giorno selezionato."""
        self.aggiorna_clienti_combobox()
        self.aggiorna_orari()
        self.lista_appuntamenti.clear()

        data_selezionata = self.input_data_visualizza.date().toPyDate()
        appuntamenti_filtrati = self.controller_appuntamenti.lista_appuntamenti_giornalieri(
            datetime.combine(data_selezionata, datetime.min.time())
        )

        for a in appuntamenti_filtrati:
            cliente = self.controller_clienti.trova_cliente(a.cliente_id)
            if cliente:
                item_text = f"{a.servizio.nome} - {cliente.nome} {cliente.cognome} - {a.data_ora.strftime('%d/%m/%Y %H:%M')} ({a.stato})"
                item = QListWidgetItem(item_text)
                item.setData(Qt.ItemDataRole.UserRole, a)  # ✅ Associa l'oggetto
                self.lista_appuntamenti.addItem(item)

    # -----------------------------
    # Selezione appuntamento
    # -----------------------------
    def seleziona_appuntamento(self):
        items = self.lista_appuntamenti.selectedItems()
        if not items:
            self.appuntamento_selezionato = None
            return
        item = items[0]
        self.appuntamento_selezionato = item.data(Qt.ItemDataRole.UserRole)

        cliente = self.controller_clienti.trova_cliente(self.appuntamento_selezionato.cliente_id)
        if cliente:
            self.input_cliente.setCurrentText(f"{cliente.nome} {cliente.cognome} ({cliente.codice_fiscale})")
        self.input_servizio.setCurrentText(self.appuntamento_selezionato.servizio.nome)
        self.input_data.setDate(self.appuntamento_selezionato.data_ora.date())
        self.aggiorna_orari()
        self.input_ora.setCurrentText(self.appuntamento_selezionato.data_ora.strftime("%H:%M"))

    # -----------------------------
    # Operazioni sugli appuntamenti
    # -----------------------------
    def prenota_appuntamento(self):
        cliente_text = self.input_cliente.currentText()
        if not cliente_text:
            QMessageBox.warning(self, "Errore", "Seleziona un cliente.")
            return
        cf = cliente_text.split("(")[-1].strip(")")
        cliente = self.controller_clienti.trova_cliente(cf)

        servizio_nome = self.input_servizio.currentText()
        servizio = next((s for s in self.servizi_controller.lista_servizi() if s.nome == servizio_nome), None)

        ora_text = self.input_ora.currentText()
        if not ora_text:
            QMessageBox.warning(self, "Errore", "Seleziona un orario disponibile.")
            return

        data = self.input_data.date().toPyDate()
        ora = datetime.strptime(ora_text, "%H:%M").time()
        data_ora = datetime.combine(data, ora)

        nuovo = self.controller_appuntamenti.prenota_appuntamento(cliente.codice_fiscale, servizio, data_ora)
        if nuovo:
            QMessageBox.information(self, "Successo", "Appuntamento prenotato!")
            self.controller_appuntamenti.appuntamenti_aggiornati.emit()
        else:
            QMessageBox.warning(self, "Errore", "Slot non disponibile o data passata.")
        self.aggiorna_lista()

    def modifica_appuntamento(self):
        if not self.appuntamento_selezionato:
            QMessageBox.warning(self, "Errore", "Seleziona un appuntamento dalla lista.")
            return
        cliente_text = self.input_cliente.currentText()
        cf = cliente_text.split("(")[-1].strip(")")
        cliente = self.controller_clienti.trova_cliente(cf)

        servizio_nome = self.input_servizio.currentText()
        servizio = next((s for s in self.servizi_controller.lista_servizi() if s.nome == servizio_nome), None)

        ora_text = self.input_ora.currentText()
        data = self.input_data.date().toPyDate()
        ora = datetime.strptime(ora_text, "%H:%M").time()
        nuova_data_ora = datetime.combine(data, ora)

        success, msg = self.controller_appuntamenti.modifica_appuntamento(
            self.appuntamento_selezionato,
            nuovo_servizio=servizio,
            nuova_data_ora=nuova_data_ora
        )
        if success:
            QMessageBox.information(self, "Successo", msg)
        else:
            QMessageBox.warning(self, "Errore", msg)
        self.aggiorna_lista()

    def disdici_appuntamento(self):
        if not self.appuntamento_selezionato:
            QMessageBox.warning(self, "Errore", "Seleziona un appuntamento dalla lista.")
            return

        conferma = QMessageBox.question(
            self, "Conferma Disdetta",
            "Sei sicuro di voler disdire questo appuntamento?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if conferma != QMessageBox.StandardButton.Yes:
            return

        penale = self.controller_appuntamenti.disdici_appuntamento(
            self.appuntamento_selezionato, datetime.now()
        )

        if penale > 0:
            self.controller_pagamenti.crea_pagamento(self.appuntamento_selezionato)
            QMessageBox.information(self, "Disdetta", "Appuntamento disdetto. Applicata penale 20€.")
        else:
            QMessageBox.information(self, "Disdetta", "Appuntamento disdetto senza penale.")

        self.aggiorna_lista()

    def completa_appuntamento(self):
        if not self.appuntamento_selezionato:
            QMessageBox.warning(self, "Errore", "Seleziona un appuntamento.")
            return
        if self.controller_appuntamenti.completa_appuntamento(self.appuntamento_selezionato):
            QMessageBox.information(self, "Completa", "Appuntamento segnato come completato.")
            self.aggiorna_lista()
        else:
            QMessageBox.warning(self, "Errore", "Non è possibile completare questo appuntamento.")

    def elimina_appuntamento(self):
        if not self.appuntamento_selezionato:
            QMessageBox.warning(self, "Errore", "Seleziona un appuntamento dalla lista.")
            return

        conferma = QMessageBox.question(
            self, "Conferma Eliminazione",
            "Sei sicuro di voler eliminare definitivamente questo appuntamento?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if conferma != QMessageBox.StandardButton.Yes:
            return

        successo = self.controller_appuntamenti.elimina_appuntamento(self.appuntamento_selezionato)
        if successo:
            QMessageBox.information(self, "Eliminato", "Appuntamento e pagamento associato eliminati.")
            self.appuntamento_selezionato = None
            self.aggiorna_lista()
        else:
            QMessageBox.warning(self, "Errore", "Impossibile eliminare l'appuntamento.")

    def aggiorna_servizi(self):
        self.input_servizio.clear()
        self.input_servizio.addItems([s.nome for s in self.servizi_controller.lista_servizi()])
