import altair as alt
import joblib
import pandas as pd
import streamlit as st
from sklearn.decomposition import TruncatedSVD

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
        raise ValueError(f"Datafilen saknar kolumner: {saknade_text}")

    return df


@st.cache_resource
def ladda_system():
    df = normalisera_kolumner(pd.read_csv("data/raw/synthetic_companies.csv"))
    preprocessor = joblib.load("data/processed/preprocessor.joblib")
    nn_model = joblib.load("data/processed/knn_model.joblib")

    vektorer = preprocessor.transform(df)
    svd = TruncatedSVD(n_components=2, random_state=42)
    koordinater_2d = svd.fit_transform(vektorer)

    return df, preprocessor, nn_model, svd, koordinater_2d


st.set_page_config(page_title="M&A-kandidatscout", layout="wide")
st.title("M&A-kandidatscout")
st.markdown(
    "Jämför bolag utifrån nyckeltal och beskrivning, och få fram de mest relevanta kandidaterna."
)

try:
    df, preprocessor, nn_model, svd, koordinater_2d = ladda_system()
except Exception:
    st.error("Kunde inte läsa in data och modeller. Kör först data_generator.py och similarity_builder.py.")
    st.stop()

st.sidebar.header("Sökning")
soeklaege = st.sidebar.radio(
    "Välj utgångspunkt:", ["Skapa egen sökprofil", "Utgå från befintligt bolag"]
)

if soeklaege == "Skapa egen sökprofil":
    st.sidebar.subheader("Sökprofil")
    branschval = sorted(df["Bransch"].unique().tolist())
    vald_bransch = st.sidebar.selectbox("Bransch", branschval)
    vald_beskrivning = st.sidebar.text_input(
        "Kort beskrivning", "Lönsamt bolag med hög kundlojalitet"
    )

    st.sidebar.subheader("Finansiella krav")
    vald_omsaettning = st.sidebar.slider("Omsättning (MSEK)", 10.0, 1500.0, 200.0)
    vald_tillvaext = st.sidebar.slider("Årlig tillväxt", -0.10, 0.50, 0.15, format="%.2f")
    vald_bruttomarginal = st.sidebar.slider("Bruttomarginal", 0.10, 0.95, 0.40, format="%.2f")
    vald_ebitda = st.sidebar.slider("EBITDA-marginal", -0.20, 0.30, 0.15, format="%.2f")
    vald_aaterkommande = st.sidebar.slider(
        "Andel återkommande intäkter", 0.0, 1.0, 0.50, format="%.2f"
    )

    st.sidebar.subheader("Bolagsfakta")
    valt_grundat = st.sidebar.slider("Grundat", 1970, 2021, 2010)
    valt_antal_anstaellda = st.sidebar.slider("Antal anställda", 1, 1000, 50)
    valt_grundarlett = st.sidebar.checkbox("Grundarlett", value=True)

    soekprofil = pd.DataFrame(
        [
            {
                "Bolagsnamn": "Din sökprofil",
                "Bransch": vald_bransch,
                "Beskrivning": vald_beskrivning,
                "Omsaettning_MSEK": vald_omsaettning,
                "Bruttomarginal": vald_bruttomarginal,
                "EBITDA_Marginal": vald_ebitda,
                "Aaterkommande_Intaekter_Andel": vald_aaterkommande,
                "Tillvaexttakt": vald_tillvaext,
                "Grundat_Aar": valt_grundat,
                "Antal_Anstaellda": valt_antal_anstaellda,
                "Grundarlett": valt_grundarlett,
            }
        ]
    )
else:
    st.sidebar.subheader("Befintligt bolag")
    bolagslista = sorted(df["Bolagsnamn"].tolist())
    valt_bolag = st.sidebar.selectbox("Välj bolag", bolagslista)
    soekprofil = df[df["Bolagsnamn"] == valt_bolag].copy()

    st.sidebar.success(
        "Valt bolag: "
        f"{valt_bolag}\n\n"
        f"Bransch: {soekprofil['Bransch'].values[0]}\n\n"
        f"Omsättning: {soekprofil['Omsaettning_MSEK'].values[0]} MSEK"
    )


if st.sidebar.button("Sök kandidater"):
    st.subheader(f"Förslag för: {soekprofil['Bolagsnamn'].values[0]}")

    soekvektor = preprocessor.transform(soekprofil.drop(columns=["Bolagsnamn"]))
    antal_grannar = 6 if soeklaege == "Utgå från befintligt bolag" else 5
    avstaand, index = nn_model.kneighbors(soekvektor, n_neighbors=antal_grannar)

    resultat = df.iloc[index[0]].copy()
    resultat["Match"] = (1 - avstaand[0]) * 100

    if soeklaege == "Utgå från befintligt bolag":
        resultat = resultat[resultat["Bolagsnamn"] != valt_bolag]

    resultat = resultat.head(5)
    resultat["Match"] = resultat["Match"].apply(lambda x: f"{x:.1f}%")

    for kolumn in ["Bruttomarginal", "EBITDA_Marginal", "Aaterkommande_Intaekter_Andel", "Tillvaexttakt"]:
        resultat[kolumn] = (resultat[kolumn] * 100).apply(lambda x: f"{x:.1f}%")

    resultat["Grundarlett"] = resultat["Grundarlett"].map({True: "Ja", False: "Nej"})

    tabell = resultat[
        [
            "Match",
            "Bolagsnamn",
            "Bransch",
            "Omsaettning_MSEK",
            "EBITDA_Marginal",
            "Aaterkommande_Intaekter_Andel",
            "Grundarlett",
            "Antal_Anstaellda",
        ]
    ].rename(
        columns={
            "Bolagsnamn": "Bolag",
            "Omsaettning_MSEK": "Omsättning (MSEK)",
            "EBITDA_Marginal": "EBITDA-marginal",
            "Aaterkommande_Intaekter_Andel": "Återkommande intäkter",
            "Antal_Anstaellda": "Anställda",
        }
    )

    st.dataframe(tabell.reset_index(drop=True), use_container_width=True)
    st.divider()

    st.subheader("Likhetskarta")
    st.caption("Röd punkt är sökprofilen. Blå punkter är de fem närmaste träffarna.")

    soekprofil_2d = svd.transform(soekvektor)

    plot_data = pd.DataFrame(
        {
            "X": koordinater_2d[:, 0],
            "Y": koordinater_2d[:, 1],
            "Bolagsnamn": df["Bolagsnamn"],
            "Bransch": df["Bransch"],
            "Omsaettning_MSEK": df["Omsaettning_MSEK"],
            "Kategori": "Övriga bolag",
        }
    )

    for rad in resultat.index:
        plot_data.loc[rad, "Kategori"] = "Topp 5"

    if soeklaege == "Utgå från befintligt bolag":
        maelindex = df[df["Bolagsnamn"] == valt_bolag].index[0]
        plot_data.loc[maelindex, "Kategori"] = "Sökprofil"
        plot_df = plot_data
    else:
        ny_rad = pd.DataFrame(
            {
                "X": soekprofil_2d[:, 0],
                "Y": soekprofil_2d[:, 1],
                "Bolagsnamn": ["Din sökprofil"],
                "Bransch": [soekprofil["Bransch"].values[0]],
                "Omsaettning_MSEK": [soekprofil["Omsaettning_MSEK"].values[0]],
                "Kategori": "Sökprofil",
            }
        )
        plot_df = pd.concat([plot_data, ny_rad], ignore_index=True)

    chart = (
        alt.Chart(plot_df)
        .mark_circle()
        .encode(
            x=alt.X("X", axis=alt.Axis(labels=False, ticks=False, title="Dimension 1")),
            y=alt.Y("Y", axis=alt.Axis(labels=False, ticks=False, title="Dimension 2")),
            color=alt.Color(
                "Kategori",
                scale=alt.Scale(
                    domain=["Övriga bolag", "Topp 5", "Sökprofil"],
                    range=["#d9d9d9", "#2b6cb0", "#d53f3f"],
                ),
            ),
            tooltip=["Bolagsnamn", "Bransch", "Omsaettning_MSEK", "Kategori"],
            size=alt.condition(alt.datum.Kategori == "Övriga bolag", alt.value(40), alt.value(220)),
            opacity=alt.condition(
                alt.datum.Kategori == "Övriga bolag", alt.value(0.45), alt.value(1.0)
            ),
        )
        .interactive()
    )

    st.altair_chart(chart, use_container_width=True)
