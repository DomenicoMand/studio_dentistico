from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QTabWidget
)
from view.clienti_view import ClientiView
from view.appuntamenti_view import AppuntamentiView
from view.pagamenti_view import PagamentiView
from view.servizi_view import ServiziView

class MainWindow(QMainWindow):
    def __init__(self, controller_principale):
        super().__init__()
        self.controller = controller_principale

        self.setWindowTitle("Studio Dentistico")
        self.setGeometry(100, 100, 900, 600)

        # Tabs principali
        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)

        # Creo le viste
        clienti_controller = self.controller.apri_sezione_clienti()
        appuntamenti_controller = self.controller.apri_sezione_appuntamenti()
        pagamenti_controller = self.controller.apri_sezione_pagamenti()
        servizi_controller = self.controller.apri_sezione_servizi()

        # Lista servizi da passare alla view degli appuntamenti
        servizi = self.controller.lista_servizi()

        self.clienti_view = ClientiView(clienti_controller)
        self.servizi_view = ServiziView(servizi_controller)
        self.appuntamenti_view = AppuntamentiView(
            appuntamenti_controller,
            clienti_controller,
            pagamenti_controller,
            servizi_controller,
        )
        self.pagamenti_view = PagamentiView(
            pagamenti_controller,
            clienti_controller)

        # Aggiungo i tab
        self.tabs.addTab(self.clienti_view, "Clienti")
        self.tabs.addTab(self.appuntamenti_view, "Appuntamenti")
        self.tabs.addTab(self.pagamenti_view, "Pagamenti")
        self.tabs.addTab(self.servizi_view, "Servizi")

        # Collego il cambio tab per aggiornare automaticamente clienti e appuntamenti
        self.tabs.currentChanged.connect(self.tab_cambiata)

    def tab_cambiata(self, index):
        """Se viene selezionata la tab Appuntamenti, aggiorna lista e combobox clienti."""
        widget = self.tabs.widget(index)
        if widget == self.appuntamenti_view:
            self.appuntamenti_view.aggiorna_lista()
            self.appuntamenti_view.aggiorna_servizi()
