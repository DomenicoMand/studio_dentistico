from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QPushButton,
    QLineEdit, QFormLayout, QListWidget, QMessageBox,
    QHBoxLayout, QDateEdit, QTextEdit
)
from PyQt6.QtCore import QDate
from datetime import datetime


class ClientiView(QWidget):
    def __init__(self, clienti_controller, appuntamenti_controller=None):
        super().__init__()
        self.controller = clienti_controller
        self.controller_appuntamenti = appuntamenti_controller  # per mostrare appuntamenti cliente
        self.cliente_selezionato = None

        layout = QVBoxLayout()

        # Lista clienti
        self.lista = QListWidget()
        self.lista.itemSelectionChanged.connect(self.seleziona_cliente)
        layout.addWidget(QLabel("Clienti registrati"))
        layout.addWidget(self.lista)

        # Form inserimento/modifica cliente
        form = QFormLayout()
        self.input_nome = QLineEdit()
        self.input_cognome = QLineEdit()
        self.input_cf = QLineEdit()
        self.input_data_nascita = QDateEdit()
        self.input_data_nascita.setCalendarPopup(True)
        self.input_data_nascita.setDate(QDate.currentDate())
        self.input_luogo_nascita = QLineEdit()
        self.input_tel = QLineEdit()
        self.input_email = QLineEdit()
        self.input_cartella = QTextEdit()
        self.input_cartella.setPlaceholderText("Note cliniche (facoltativo)")

        form.addRow("Nome:", self.input_nome)
        form.addRow("Cognome:", self.input_cognome)
        form.addRow("Codice Fiscale:", self.input_cf)
        form.addRow("Data di nascita:", self.input_data_nascita)
        form.addRow("Luogo di nascita:", self.input_luogo_nascita)
        form.addRow("Telefono:", self.input_tel)
        form.addRow("Email:", self.input_email)
        form.addRow("Cartella clinica:", self.input_cartella)

        layout.addLayout(form)

        # Bottoni
        btn_layout = QHBoxLayout()
        btn_aggiungi = QPushButton("Aggiungi")
        btn_aggiungi.clicked.connect(self.aggiungi_cliente)
        btn_modifica = QPushButton("Modifica")
        btn_modifica.clicked.connect(self.modifica_cliente)
        btn_rimuovi = QPushButton("Rimuovi")
        btn_rimuovi.clicked.connect(self.rimuovi_cliente)
        btn_layout.addWidget(btn_aggiungi)
        btn_layout.addWidget(btn_modifica)
        btn_layout.addWidget(btn_rimuovi)
        layout.addLayout(btn_layout)



        self.setLayout(layout)

        # Connessione segnale aggiornamento appuntamenti, se esiste il controller
        if self.controller_appuntamenti:
            self.controller_appuntamenti.appuntamenti_aggiornati.connect(
                self._on_appuntamenti_aggiornati
            )

        self.aggiorna_lista()

    # -----------------------------
    # Aggiornamento interfaccia
    # -----------------------------
    def aggiorna_lista(self):
        self.lista.clear()
        for cliente in self.controller.lista_clienti():
            self.lista.addItem(f"{cliente.nome} {cliente.cognome} - {cliente.codice_fiscale}")
            # Aggiorna anche lista appuntamenti se c'è un cliente selezionato
            self.aggiorna_lista_appuntamenti_cliente(self.cliente_selezionato)

    def aggiorna_lista_appuntamenti_cliente(self, cliente=None):
        """Aggiorna la lista appuntamenti del cliente selezionato."""
        if not cliente or not self.controller_appuntamenti:
            return
        # recupera appuntamenti associati
        appuntamenti = self.controller_appuntamenti.appuntamenti_cliente(self.cliente_selezionato.codice_fiscale)

    # -----------------------------
    # Selezione cliente
    # -----------------------------
    def seleziona_cliente(self):
        items = self.lista.selectedItems()
        if items:
            testo = items[0].text()
            cf = testo.split(" - ")[1]
            self.cliente_selezionato = self.controller.trova_cliente(cf)
            if not self.cliente_selezionato:
                return

            # Popolo il form con i dati
            self.input_nome.setText(self.cliente_selezionato.nome)
            self.input_cognome.setText(self.cliente_selezionato.cognome)
            self.input_cf.setText(self.cliente_selezionato.codice_fiscale)

            try:
                data = datetime.strptime(self.cliente_selezionato.data_nascita, "%Y-%m-%d").date()
                self.input_data_nascita.setDate(QDate(data.year, data.month, data.day))
            except Exception:
                self.input_data_nascita.setDate(QDate.currentDate())

            self.input_luogo_nascita.setText(self.cliente_selezionato.luogo_nascita)
            self.input_tel.setText(self.cliente_selezionato.telefono)
            self.input_email.setText(self.cliente_selezionato.email)
            self.input_cartella.setPlainText(self.cliente_selezionato.cartella_clinica)

            # Aggiorna appuntamenti del cliente
            self.aggiorna_lista_appuntamenti_cliente(self.cliente_selezionato)
        else:
            self.cliente_selezionato = None


    # -----------------------------
    # Operazioni sui clienti
    # -----------------------------
    def aggiungi_cliente(self):
        nome = self.input_nome.text()
        cognome = self.input_cognome.text()
        cf = self.input_cf.text()
        data_nascita = self.input_data_nascita.date().toString("yyyy-MM-dd")
        luogo_nascita = self.input_luogo_nascita.text()
        tel = self.input_tel.text()
        email = self.input_email.text()
        cartella = self.input_cartella.toPlainText()

        if nome and cognome and cf:
            self.controller.aggiungi_cliente(
                nome=nome, cognome=cognome, codice_fiscale=cf,
                data_nascita=data_nascita, luogo_nascita=luogo_nascita,
                telefono=tel, email=email, cartella_clinica=cartella
            )
            self.aggiorna_lista()
            QMessageBox.information(self, "Successo", "Cliente aggiunto!")
        else:
            QMessageBox.warning(self, "Errore", "Compila almeno Nome, Cognome e Codice Fiscale.")

    def modifica_cliente(self):
        if not self.cliente_selezionato:
            QMessageBox.warning(self, "Errore", "Seleziona un cliente dalla lista.")
            return

        nuovi_dati = {
            "nome": self.input_nome.text(),
            "cognome": self.input_cognome.text(),
            "codice_fiscale": self.input_cf.text(),
            "data_nascita": self.input_data_nascita.date().toString("yyyy-MM-dd"),
            "luogo_nascita": self.input_luogo_nascita.text(),
            "telefono": self.input_tel.text(),
            "email": self.input_email.text(),
            "cartella_clinica": self.input_cartella.toPlainText()
        }

        if self.controller.modifica_cliente(self.cliente_selezionato.codice_fiscale, nuovi_dati):
            self.aggiorna_lista()
            QMessageBox.information(self, "Successo", "Cliente modificato!")
        else:
            QMessageBox.warning(self, "Errore", "Modifica fallita.")

    def rimuovi_cliente(self):
        if not self.cliente_selezionato:
            QMessageBox.warning(self, "Errore", "Seleziona un cliente dalla lista.")
            return

        conferma = QMessageBox.question(
            self, "Conferma Rimozione",
            f"Sei sicuro di voler rimuovere {self.cliente_selezionato.nome} {self.cliente_selezionato.cognome}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if conferma == QMessageBox.StandardButton.Yes:
            self.controller.elimina_cliente(self.cliente_selezionato.codice_fiscale)
            self.cliente_selezionato = None
            self.aggiorna_lista()

        # -----------------------------
        # Segnale aggiornamento appuntamenti
        # -----------------------------
    def _on_appuntamenti_aggiornati(self):
        """Aggiorna automaticamente la lista appuntamenti del cliente selezionato."""
        if self.cliente_selezionato:
            self.aggiorna_lista_appuntamenti_cliente(self.cliente_selezionato)

