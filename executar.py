"""Execute o notebook com o mesmo interpretador deste processo."""
import os
from pathlib import Path


def executar():
    raiz = Path(__file__).resolve().parent
    os.chdir(raiz)
    saida = raiz / "outputs"
    saida.mkdir(exist_ok=True)
    for variavel, pasta in [("IPYTHONDIR", "ipython"), ("JUPYTER_RUNTIME_DIR", "runtime"),
                            ("MPLCONFIGDIR", "matplotlib")]:
        os.environ[variavel] = str(saida / pasta)
    os.environ["MPLBACKEND"] = "Agg"
    import nbformat
    from nbclient import NotebookClient

    notebook = nbformat.read(raiz / "tema4.ipynb", as_version=4)
    cliente = NotebookClient(notebook, timeout=600, kernel_name="python3")
    cliente.execute(cwd=str(raiz))
    nbformat.write(notebook, saida / "tema4.ipynb")
    print("Notebook executado:", saida / "tema4.ipynb")


if __name__ == "__main__":
    executar()
