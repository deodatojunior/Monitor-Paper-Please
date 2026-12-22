"""Pastas usadas pelas ferramentas de treino."""
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
TELAS = RAIZ / "testes" / "telas"
CAPTURAS, PARTIDAS, REFERENCIAS = TELAS / "capturas", TELAS / "partidas", TELAS / "referencias"
MARCAS = RAIZ / "src" / "monitor_papers" / "recursos" / "marcas"
