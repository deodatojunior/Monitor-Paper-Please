"""Roda todos os testes ao mesmo tempo, cada assunto no seu processo. Um so: python testes/testar.py rostos"""
import glob, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

AQUI = os.path.dirname(os.path.abspath(__file__))


def rodar(arquivo):
    t = time.time()
    r = subprocess.run([sys.executable, arquivo], capture_output=True, text=True, encoding="utf-8", errors="replace",
                       env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    nome = os.path.basename(arquivo)[5:-3]
    print(f"{'ok' if r.returncode == 0 else 'FALHOU':7}{nome:14}{time.time() - t:5.1f} s", flush=True)
    return "" if r.returncode == 0 else f"\n== {nome}\n{r.stdout[-1500:]}{r.stderr}"


def main(nomes):
    sys.stdout.reconfigure(encoding="utf-8")
    arquivos = [os.path.join(AQUI, f"test_{n}.py") for n in nomes] or sorted(glob.glob(os.path.join(AQUI, "test_*.py")))
    with ThreadPoolExecutor(max(1, min(4, (os.cpu_count() or 2) - 1))) as p:
        erros = [e for e in p.map(rodar, arquivos) if e]
    if erros or not arquivos:
        print(*erros, "\nHÁ TESTES COM ERRO", sep="\n")
        return 1
    print("TODOS OS TESTES PASSARAM" if not nomes else "PASSOU")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
