import unittest
from unittest.mock import MagicMock
from datetime import datetime, timedelta
from model.pagamento import Pagamento
from model.servizio import Servizio
from model.appuntamento import Appuntamento
from controller.pagamenti_controller import PagamentiController

class TestPagamentiController(unittest.TestCase):

    def setUp(self):
        # Servizio fittizio
        self.servizio = Servizio("Visita", 50, 1, 30, "Controllo dentale")
        self.data_ora = datetime.now() + timedelta(days=1)
        self.appuntamento = Appuntamento("CF123", self.servizio, self.data_ora)

        # Lista e storage mockati
        self.pagamenti = []
        self.mock_storage = MagicMock()
        self.mock_storage.carica.return_value = []

        self.controller = PagamentiController(self.pagamenti, self.mock_storage)

    def test_crea_pagamento(self):
        pagamento = self.controller.crea_pagamento(self.appuntamento)
        self.assertEqual(len(self.pagamenti), 1)
        self.assertEqual(pagamento.cliente_id, "CF123")
        self.mock_storage.salva.assert_called()

    def test_aggiorna_pagamento_nuovo(self):
        pagamento = self.controller.aggiorna_pagamento(self.appuntamento)
        self.assertEqual(len(self.pagamenti), 1)
        self.assertEqual(pagamento.cliente_id, "CF123")

    def test_elimina_pagamento(self):
        # Precarico un pagamento
        self.controller.crea_pagamento(self.appuntamento)
        esito = self.controller.elimina_pagamento(self.appuntamento)
        self.assertTrue(esito)
        self.assertEqual(len(self.pagamenti), 0)

    def test_elimina_pagamento_non_esistente(self):
        esito = self.controller.elimina_pagamento(self.appuntamento)
        self.assertFalse(esito)

    def test_paga(self):
        pagamento = self.controller.crea_pagamento(self.appuntamento)
        self.controller.paga(pagamento)
        self.assertEqual(pagamento.stato, "confermato")

    def test_chiusura_giornata(self):
        # Creo due pagamenti: uno confermato, uno sospeso
        p1 = self.controller.crea_pagamento(self.appuntamento)
        p1.stato = "confermato"
        p2 = self.controller.crea_pagamento(self.appuntamento)
        p2.stato = "sospeso"
        self.controller.chiusura_giornata()
        # p1 finisce nello storico, p2 no
        self.assertIn(p1, self.controller.storico)
        self.assertNotIn(p2, self.controller.storico)

if __name__ == "__main__":
    unittest.main()
