import os
import pickle
from unittest.mock import mock_open, patch
import unittest

from dati_manager.storage import StorageManager

class TestStorageManager(unittest.TestCase):
    def setUp(self):
        self.sm = StorageManager(base_dir="TestDati")

    @patch("builtins.open", new_callable=mock_open)
    @patch("pickle.dump")
    def test_salva_pickle(self, mock_pickle_dump, mock_file):
        dati = {"chiave": "valore"}
        self.sm.salva("test.pkl", dati)
        mock_file.assert_called_once_with(os.path.join("TestDati", "test.pkl"), "wb")
        mock_pickle_dump.assert_called_once()

    @patch("os.path.exists", return_value=True)
    @patch("builtins.open", new_callable=mock_open, read_data=pickle.dumps({"chiave": "valore"}))
    @patch("pickle.load", return_value={"chiave": "valore"})
    def test_carica_pickle_esistente(self, mock_pickle_load, mock_file, mock_exists):
        risultato = self.sm.carica("test.pkl")
        self.assertEqual(risultato, {"chiave": "valore"})
        mock_file.assert_called_once_with(os.path.join("TestDati", "test.pkl"), "rb")
        mock_pickle_load.assert_called_once()

    @patch("os.path.exists", return_value=False)
    def test_carica_pickle_non_esistente(self, mock_exists):
        risultato = self.sm.carica("test.pkl", default=[])
        self.assertEqual(risultato, [])

if __name__ == "__main__":
    unittest.main()
