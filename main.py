import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REQUIREMENTS = ROOT / "requirements.txt"


def koer_steg(namn: str, kommando: list[str]) -> None:
    print(f"{namn}...")
    subprocess.run(kommando, check=True, cwd=ROOT)


def installera_beroenden() -> None:
    if not REQUIREMENTS.exists():
        raise FileNotFoundError(
            f"Kunde inte hitta {REQUIREMENTS.name}. Skapa filen och försök igen."
        )
    koer_steg(
        f"Steg 1/4: Installerar beroenden från {REQUIREMENTS.name}",
        [sys.executable, "-m", "pip", "install", "-r", str(REQUIREMENTS)],
    )


def main() -> None:
    print("Startar arbetsflödet för M&A-kandidatscout")
    installera_beroenden()
    koer_steg("Steg 2/4: Skapar data", [sys.executable, "src/data_generator.py"])
    koer_steg("Steg 3/4: Bygger likhetsmodell", [sys.executable, "src/similarity_builder.py"])
    koer_steg(
        "Steg 4/4: Startar webbappen",
        [sys.executable, "-m", "streamlit", "run", "src/app.py"],
    )


if __name__ == "__main__":
    main()
