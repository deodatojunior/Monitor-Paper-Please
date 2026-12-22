"""python -m monitor_papers [segundos]"""
import sys
from .monitor import main


def iniciar():
    main(float(sys.argv[1]) if len(sys.argv) > 1 else None)


if __name__ == "__main__":
    iniciar()
