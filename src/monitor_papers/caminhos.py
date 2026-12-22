"""Onde ficam os arquivos do monitor."""
from pathlib import Path

PACOTE = Path(__file__).resolve().parent
RECURSOS = str(PACOTE / "recursos")               # letras e marcas que ele reconhece
_raiz = PACOTE.parents[1]
# na pasta do projeto grava em dados/; instalado como pacote comum, na pasta do usuario
SAIDA = str(_raiz / "dados" if (_raiz / "pyproject.toml").exists() else Path.home() / "Monitor Papers")
