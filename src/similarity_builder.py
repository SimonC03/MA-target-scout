import os

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.neighbors import NearestNeighbors
from sklearn.preprocessing import MinMaxScaler, OneHotEncoder, StandardScaler

GAMLA_KOLUMNNAMN = {
    "Company_Name": "Bolagsnamn",
    "Industry": "Bransch",
    "Description": "Beskrivning",
    "Revenue_MSEK": "Omsaettning_MSEK",
    "Gross_Margin": "Bruttomarginal",
    "EBITDA_Margin": "EBITDA_Marginal",
    "Recurring_Revenue_Pct": "Aaterkommande_Intaekter_Andel",
    "Growth_Rate": "Tillvaexttakt",
    "Year_Founded": "Grundat_Aar",
    "Employees": "Antal_Anstaellda",
    "Founder_Led": "Grundarlett",
    "Omsättning_MSEK": "Omsaettning_MSEK",
    "Återkommande_Intäkter_Andel": "Aaterkommande_Intaekter_Andel",
    "Tillväxttakt": "Tillvaexttakt",
    "Antal_Anställda": "Antal_Anstaellda",
}

OBLIGATORISKA_KOLUMNER = [
    "Bolagsnamn",
    "Bransch",
    "Beskrivning",
    "Omsaettning_MSEK",
    "Bruttomarginal",
    "EBITDA_Marginal",
    "Aaterkommande_Intaekter_Andel",
    "Tillvaexttakt",
    "Grundat_Aar",
    "Antal_Anstaellda",
    "Grundarlett",
]


def normalisera_kolumner(df: pd.DataFrame) -> pd.DataFrame:
    ersaettning = {gammal: ny for gammal, ny in GAMLA_KOLUMNNAMN.items() if gammal in df.columns}
    if ersaettning:
        df = df.rename(columns=ersaettning)

    saknade = [kolumn for kolumn in OBLIGATORISKA_KOLUMNER if kolumn not in df.columns]
    if saknade:
        saknade_text = ", ".join(saknade)
        raise ValueError(
            "Datafilen saknar kolumner som krävs för indexbygget. "
            f"Saknade kolumner: {saknade_text}"
        )

    return df


def bygg_likhetsindex() -> None:
    print("1/3 Laddar bolagsdata...")
    df = normalisera_kolumner(pd.read_csv("data/raw/synthetic_companies.csv"))

    print("2/3 Bygger transformerare och vektorer...")
    numeriska_kolumner = [
        "Omsaettning_MSEK",
        "Bruttomarginal",
        "EBITDA_Marginal",
        "Aaterkommande_Intaekter_Andel",
        "Tillvaexttakt",
        "Grundat_Aar",
        "Antal_Anstaellda",
    ]

    preprocessor = ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), numeriska_kolumner),
            ("cat", OneHotEncoder(handle_unknown="ignore"), ["Bransch"]),
            ("bool", MinMaxScaler(), ["Grundarlett"]),
            ("text", TfidfVectorizer(max_features=100), "Beskrivning"),
        ]
    )

    vektorer = preprocessor.fit_transform(df)

    print("3/3 Tränar likhetsmodellen...")
    nn_model = NearestNeighbors(n_neighbors=10, metric="cosine")
    nn_model.fit(vektorer)

    os.makedirs("data/processed", exist_ok=True)
    joblib.dump(preprocessor, "data/processed/preprocessor.joblib")
    joblib.dump(nn_model, "data/processed/knn_model.joblib")
    print("Klart. Modellerna är sparade i data/processed")


if __name__ == "__main__":
    bygg_likhetsindex()
