import unittest
from datetime import datetime, time, timedelta
from model.agenda import Agenda
from model.appuntamento import Appuntamento
from model.servizio import Servizio

class TestAgenda(unittest.TestCase):

    def setUp(self):
        self.agenda = Agenda()
        self.servizio = Servizio("Igiene orale", 80, 1, 60, "Pulizia dentale")

    def crea_appuntamento(self, giorno, ora, minuti=0, durata=60):
        data_ora = datetime.now().replace(hour=ora, minute=minuti, second=0, microsecond=0)
        # Forziamo il giorno (weekday) a quello passato, spostando la data
        while data_ora.weekday() != giorno:
            data_ora += timedelta(days=1)
        return Appuntamento("CF1234567890", self.servizio, data_ora)

    def test_verifica_orario_validi(self):
        # Lunedi, 10:00 (dentro orario)
        app = self.crea_appuntamento(0, 10)
        self.assertTrue(self.agenda._verifica_orario(app))

        # Sabato (giorno non aperto)
        app = self.crea_appuntamento(5, 10)
        self.assertFalse(self.agenda._verifica_orario(app))

        # Orario prima apertura
        app = self.crea_appuntamento(0, 8)
        self.assertFalse(self.agenda._verifica_orario(app))

        # Orario tra gli slot di apertura
        app = self.crea_appuntamento(0, 14)
        self.assertFalse(self.agenda._verifica_orario(app))

        # Orario dopo chiusura
        app = self.crea_appuntamento(0, 20)
        self.assertFalse(self.agenda._verifica_orario(app))

    def test_sovrapposizione(self):
        # Aggiungo un appuntamento
        app1 = self.crea_appuntamento(0, 10)
        self.agenda.appuntamenti.append(app1)

        # Nuovo appuntamento che si sovrappone
        app2 = self.crea_appuntamento(0, 10, minuti=30)
        self.assertTrue(self.agenda._sovrapposizione(app2))

        # Nuovo appuntamento che non si sovrappone
        app3 = self.crea_appuntamento(0, 12)
        self.assertFalse(self.agenda._sovrapposizione(app3))

    def test_aggiungi_appuntamento(self):
        app = self.crea_appuntamento(0, 10)
        # Prima agenda è vuota, validità vera
        self.assertTrue(self.agenda.aggiungi_appuntamento(app))

        # Appuntamento non valido (sabato)
        app_sab = self.crea_appuntamento(5, 10)
        self.assertFalse(self.agenda.aggiungi_appuntamento(app_sab))

        # Aggiungo app1, poi provo a sovrapporre app2
        app1 = self.crea_appuntamento(0, 10)
        self.agenda.appuntamenti.append(app1)
        app2 = self.crea_appuntamento(0, 10, minuti=30)
        self.assertFalse(self.agenda.aggiungi_appuntamento(app2))

    def test_disdici_appuntamento(self):
        app = self.crea_appuntamento(0, 10)
        self.agenda.appuntamenti.append(app)
        richiesta = app.data_ora - timedelta(days=1)
        self.agenda.disdici_appuntamento(app, richiesta)
        self.assertEqual(app.stato, "disdetto")

if __name__ == "__main__":
    unittest.main()
