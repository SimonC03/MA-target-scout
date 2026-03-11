import os
import random

import numpy as np
import pandas as pd
from faker import Faker

fake = Faker("sv_SE")
Faker.seed(42)
np.random.seed(42)
random.seed(42)

BRANSCHER = [
    "Industriell automation",
    "Flödes- och processteknik",
    "Energi och vatten",
    "Elektrifiering",
    "Programvara som tjänst",
    "E-handel",
    "Hälsovård",
    "Fastigheter",
]

BRANSCHFOKUS = {
    "Industriell automation": ["processeffektivitet", "styrsystem", "serviceavtal"],
    "Flödes- och processteknik": ["pumpar och ventiler", "energianvändning", "underhåll"],
    "Energi och vatten": ["infrastruktur", "driftstabilitet", "långsiktiga kontrakt"],
    "Elektrifiering": ["nätanslutning", "effektbalansering", "installationsprojekt"],
    "Programvara som tjänst": ["abonnemangsaffärer", "produktutveckling", "churn-kontroll"],
    "E-handel": ["kundanskaffning", "returlogistik", "marginalstyrning"],
    "Hälsovård": ["kvalitetssystem", "patientsäkerhet", "regulatorisk uppföljning"],
    "Fastigheter": ["förvaltning", "energirenovering", "hyresgästrelationer"],
}

BESKRIVNINGSMALLAR = [
    "Bolaget är verksamt inom {bransch} och fokuserar på {fokus}.",
    "Verksamheten finns i {bransch} med tydligt fokus på {fokus}.",
    "Teamet arbetar inom {bransch}, framför allt med {fokus}.",
]


def skapa_beskrivning(bransch: str) -> str:
    fokus = random.choice(BRANSCHFOKUS[bransch])
    mall = random.choice(BESKRIVNINGSMALLAR)
    tillaegg = random.choice(
        [
            "Har en stabil kundbas och återkommande försäljning.",
            "Växer framför allt genom långsiktiga kundrelationer.",
            "Kombinerar projektintäkter med service- och supportavtal.",
        ]
    )
    return f"{mall.format(bransch=bransch.lower(), fokus=fokus)} {tillaegg}"


def skapa_fiktiva_bolag(antal_bolag: int = 10_000) -> None:
    print(f"Skapar {antal_bolag} fiktiva bolag...")
    poster = []

    for _ in range(antal_bolag):
        bolagsnamn = fake.company()
        bransch = random.choice(BRANSCHER)

        omsaettning_msek = round(np.random.uniform(10, 1500), 1)
        tillvaexttakt = round(np.random.uniform(-0.10, 0.50), 3)
        grundat_aar = random.randint(1970, 2021)
        grundarlett = random.choice([True, False])

        if bransch == "Programvara som tjänst":
            bruttomarginal = round(np.random.uniform(0.60, 0.95), 3)
            ebitda_marginal = round(np.random.uniform(-0.20, 0.25), 3)
            aaterkommande_intaekter_andel = round(np.random.uniform(0.70, 0.99), 3)
            antal_anstaellda = int(omsaettning_msek / 1.5)
        elif bransch in ["Industriell automation", "Flödes- och processteknik"]:
            bruttomarginal = round(np.random.uniform(0.30, 0.55), 3)
            ebitda_marginal = round(np.random.uniform(0.08, 0.25), 3)
            aaterkommande_intaekter_andel = round(np.random.uniform(0.10, 0.40), 3)
            antal_anstaellda = int(omsaettning_msek / 2.5)
        else:
            bruttomarginal = round(np.random.uniform(0.20, 0.60), 3)
            ebitda_marginal = round(np.random.uniform(-0.05, 0.20), 3)
            aaterkommande_intaekter_andel = round(np.random.uniform(0.05, 0.60), 3)
            antal_anstaellda = int(omsaettning_msek / 2.0)

        poster.append(
            {
                "Bolagsnamn": bolagsnamn,
                "Bransch": bransch,
                "Beskrivning": skapa_beskrivning(bransch),
                "Omsaettning_MSEK": omsaettning_msek,
                "Bruttomarginal": bruttomarginal,
                "EBITDA_Marginal": ebitda_marginal,
                "Aaterkommande_Intaekter_Andel": aaterkommande_intaekter_andel,
                "Tillvaexttakt": tillvaexttakt,
                "Grundat_Aar": grundat_aar,
                "Antal_Anstaellda": max(1, antal_anstaellda),
                "Grundarlett": grundarlett,
            }
        )

    df = pd.DataFrame(poster)
    os.makedirs("data/raw", exist_ok=True)
    filsoekvaeg = "data/raw/synthetic_companies.csv"
    df.to_csv(filsoekvaeg, index=False)
    print(f"Klar. Filen finns i {filsoekvaeg}")


if __name__ == "__main__":
    skapa_fiktiva_bolag()
