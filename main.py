import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def koer_steg(namn: str, kommando: list[str]) -> None:
    print(f"{namn}...")
    subprocess.run(kommando, check=True, cwd=ROOT)


def main() -> None:
    print("Startar arbetsflödet för M&A-kandidatscout")
    koer_steg("Steg 1/3: Skapar data", [sys.executable, "src/data_generator.py"])
    koer_steg("Steg 2/3: Bygger likhetsmodell", [sys.executable, "src/similarity_builder.py"])
    koer_steg("Steg 3/3: Startar webbappen", ["streamlit", "run", "src/app.py"])


if __name__ == "__main__":
    main()
