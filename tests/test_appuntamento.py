import unittest
from datetime import datetime, timedelta
from model.appuntamento import Appuntamento
from model.servizio import Servizio

class TestAppuntamento(unittest.TestCase):

    def setUp(self):
        # Servizio di esempio: durata 90 minuti
        self.servizio = Servizio("Igiene orale", 80, 1, 90, "Pulizia dentale")

        # Data/ora appuntamento: domani alle 10:00
        self.data_ora = datetime.now() + timedelta(days=1)
        self.data_ora = self.data_ora.replace(hour=10, minute=0, second=0, microsecond=0)

        # Appuntamento di prova
        self.appuntamento = Appuntamento("CF1234567890", self.servizio, self.data_ora)

    def test_inizializzazione(self):
        self.assertEqual(self.appuntamento.cliente_id, "CF1234567890")
        self.assertEqual(self.appuntamento.servizio.nome, "Igiene orale")
        self.assertEqual(self.appuntamento.data_ora, self.data_ora)
        self.assertEqual(self.appuntamento.durata, timedelta(minutes=90))
        self.assertEqual(self.appuntamento.stato, "programmato")
        self.assertEqual(self.appuntamento.penale, 0.0)

    def test_termina(self):
        self.appuntamento.termina()
        self.assertEqual(self.appuntamento.stato, "completato")

    def test_annulla_senza_penale(self):
        # disdetta con più di 24h di anticipo: no penale
        richiesta_disdetta = self.data_ora - timedelta(days=2)
        self.appuntamento.annulla(richiesta_disdetta)
        self.assertEqual(self.appuntamento.stato, "disdetto")
        self.assertEqual(self.appuntamento.penale, 0.0)

    def test_annulla_con_penale(self):
        # disdetta entro 24h: penale 20
        richiesta_disdetta = self.data_ora - timedelta(hours=10)
        self.appuntamento.annulla(richiesta_disdetta)
        self.assertEqual(self.appuntamento.stato, "disdetto")
        self.assertEqual(self.appuntamento.penale, 20.0)

    def test_orario_fine(self):
        expected_fine = self.data_ora + timedelta(minutes=90)
        self.assertEqual(self.appuntamento.orario_fine(), expected_fine)

    def test_str(self):
        s = str(self.appuntamento)
        self.assertIn("Igiene orale", s)
        self.assertIn("CF1234567890", s)
        self.assertIn("programmato", s)

if __name__ == "__main__":
    unittest.main()
