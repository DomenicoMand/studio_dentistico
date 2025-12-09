import os
import pickle
from typing import Any

class StorageManager:
    def __init__(self, base_dir: str = "Dati"):
        self.base_dir = base_dir
        os.makedirs(self.base_dir, exist_ok=True)

    def _percorso_file(self, nome_file: str) -> str:
        return os.path.join(self.base_dir, nome_file)

    def salva(self, nome_file: str, dati: Any):
        """Salva i dati in formato pickle."""
        percorso = self._percorso_file(nome_file)
        with open(percorso, "wb") as f:
            pickle.dump(dati, f)

    def carica(self, nome_file: str, default: Any = None) -> Any:
        """Carica dati da file pickle. Se non esiste, ritorna default."""
        percorso = self._percorso_file(nome_file)
        if not os.path.exists(percorso):
            return default
        with open(percorso, "rb") as f:
            return pickle.load(f)
