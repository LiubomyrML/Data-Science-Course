from pathlib import Path

import nbformat
from nbclient import NotebookClient

PROJECT_DIR = Path(__file__).resolve().parent
NOTEBOOKS = ("medical_diagnosis.ipynb", "regression_svd.ipynb")


def main():
    for notebook_name in NOTEBOOKS:
        notebook_path = PROJECT_DIR / notebook_name
        notebook = nbformat.read(notebook_path, as_version=4)
        client = NotebookClient(
            notebook,
            timeout=1800,
            startup_timeout=1800,
            kernel_name="python3",
            resources={"metadata": {"path": str(PROJECT_DIR)}},
        )
        executed = client.execute()
        nbformat.write(executed, notebook_path)
        print(f"Executed and saved {notebook_name}")


if __name__ == "__main__":
    main()
