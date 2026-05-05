import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(page_title="Market Intelligence Tool", layout="wide")


def find_file(filename: str) -> Path:
    candidates = [Path("data") / filename, Path(filename), Path("output") / filename]
    for path in candidates:
        if path.exists():
            return path
    raise FileNotFoundError(f"Datei nicht gefunden: {filename}")


@st.cache_data
def load_data():
    companies = pd.read_csv(find_file("companies.csv"))
    submarkets = pd.read_csv(find_file("submarkets.csv"))
    return companies, submarkets


def apply_filters(df, selected_submarket, selected_country, search_term):
    filtered = df.copy()
    if selected_submarket != "Alle":
        filtered = filtered[filtered["sub_market"] == selected_submarket]
    if selected_country != "Alle":
        filtered = filtered[filtered["country"] == selected_country]
    if search_term:
        filtered = filtered[
            filtered["company_name"].str.contains(search_term, case=False, na=False)
            | filtered["application"].str.contains(search_term, case=False, na=False)
            | filtered["short_description"].str.contains(search_term, case=False, na=False)
            | filtered["city"].str.contains(search_term, case=False, na=False)
        ]
    return filtered


try:
    base_companies, submarkets = load_data()
except Exception as e:
    st.error(f"Fehler beim Laden der CSV-Dateien: {e}")
    st.stop()

required_columns = [
    "company_name", "sub_market", "application", "country", "city",
    "latitude", "longitude", "short_description"
]
missing = [c for c in required_columns if c not in base_companies.columns]
if missing:
    st.error(f"In companies.csv fehlen diese Spalten: {', '.join(missing)}")
    st.stop()

if "companies" not in st.session_state:
    st.session_state.companies = base_companies.copy()

companies = st.session_state.companies.copy()
companies["latitude"] = pd.to_numeric(companies["latitude"], errors="coerce")
companies["longitude"] = pd.to_numeric(companies["longitude"], errors="coerce")

st.title("Market Intelligence Tool")
st.caption("Schneller MVP zur Erfassung relevanter Unternehmen, Standorte und Marktinformationen pro Sub-Markt")

with st.expander("So benutzt du die Demo", expanded=True):
    st.markdown(
        """
        1. Wähle links einen **Sub-Markt** und optional ein **Land** aus.  
        2. Sieh dir unten die **Firmenliste** und rechts die **Weltkarte** an.  
        3. Wähle unter der Tabelle eine Firma aus, um ihre Details besser zu lesen.  
        4. Unten findest du die wichtigsten **Marktinformationen** zum gewählten Sub-Markt.  
        5. Über das Formular kannst du testweise eine neue Firma hinzufügen.
        """
    )

with st.sidebar:
    st.header("Navigation")
    submarket_options = ["Alle"] + sorted(companies["sub_market"].dropna().unique().tolist())
    country_options = ["Alle"] + sorted(companies["country"].dropna().unique().tolist())

    selected_submarket = st.selectbox("1. Sub-Markt wählen", submarket_options)
    selected_country = st.selectbox("2. Land filtern", country_options)
    search_term = st.text_input("3. Suche nach Firma, Stadt oder Anwendung")
    st.divider()
    st.markdown("**Tipp für die Demo:**")
    st.write("Wähle zuerst 'Alle' Länder, damit die Weltkarte mehr Punkte zeigt.")

filtered = apply_filters(companies, selected_submarket, selected_country, search_term)

k1, k2, k3 = st.columns(3)
k1.metric("Firmen im Datensatz", len(companies))
k2.metric("Firmen in aktueller Auswahl", len(filtered))
k3.metric("Abgedeckte Länder", filtered["country"].nunique() if not filtered.empty else 0)

st.subheader("Neue Firma erfassen")
with st.form("add_company_form"):
    c1, c2, c3 = st.columns(3)
    company_name = c1.text_input("Unternehmen")
    sub_market = c2.text_input("Sub-Markt", value="" if selected_submarket == "Alle" else selected_submarket)
    application = c3.text_input("Anwendung")

    c4, c5, c6, c7 = st.columns(4)
    country = c4.text_input("Land")
    city = c5.text_input("Stadt")
    latitude = c6.number_input("Latitude", value=0.0, format="%.6f")
    longitude = c7.number_input("Longitude", value=0.0, format="%.6f")

    short_description = st.text_area("Kurzbeschreibung")
    submitted = st.form_submit_button("Firma hinzufügen")

if submitted and company_name and sub_market and country and city:
    new_row = pd.DataFrame([{
        "company_name": company_name,
        "sub_market": sub_market,
        "application": application,
        "country": country,
        "city": city,
        "latitude": latitude,
        "longitude": longitude,
        "short_description": short_description,
    }])
    st.session_state.companies = pd.concat([st.session_state.companies, new_row], ignore_index=True)
    companies = st.session_state.companies.copy()
    filtered = apply_filters(companies, selected_submarket, selected_country, search_term)
    st.success("Firma wurde erfolgreich zur Session hinzugefügt.")

left, right = st.columns([1.1, 1])

with left:
    st.subheader("Firmenliste")
    st.caption("Hier siehst du die aktuell gefilterten Unternehmen. Für die Demo reicht es, kurz 1–2 Zeilen zu zeigen.")
    display_df = filtered[["company_name", "sub_market", "application", "country", "city", "short_description"]].copy()
    st.dataframe(display_df, use_container_width=True, hide_index=True, height=320)

    selected_company = st.selectbox(
        "Firma für Detailansicht auswählen",
        ["Keine Auswahl"] + filtered["company_name"].tolist() if not filtered.empty else ["Keine Auswahl"]
    )

with right:
    st.subheader("Weltkarte")
    st.caption("Die Punkte zeigen, wo relevante Unternehmen im gewählten Sub-Markt sitzen.")
    map_df = filtered.dropna(subset=["latitude", "longitude"])
    if not map_df.empty:
        fig = px.scatter_geo(
            map_df,
            lat="latitude",
            lon="longitude",
            hover_name="company_name",
            hover_data=["city", "country", "application"],
            color="country",
        )
        fig.update_traces(marker=dict(size=10))
        fig.update_layout(height=420, margin=dict(l=0, r=0, t=20, b=0))
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Keine gültigen Koordinaten vorhanden.")

st.subheader("Detailansicht Unternehmen")
if selected_company != "Keine Auswahl" and not filtered.empty:
    row = filtered[filtered["company_name"] == selected_company].iloc[0]
    d1, d2, d3 = st.columns(3)
    d1.markdown(f"**Unternehmen:** {row['company_name']}")
    d2.markdown(f"**Standort:** {row['city']}, {row['country']}")
    d3.markdown(f"**Anwendung:** {row['application']}")
    st.markdown(f"**Kurzbeschreibung:** {row['short_description']}")
else:
    st.info("Wähle oben eine Firma aus, um Details anzuzeigen.")

st.subheader("Sub-Markt-Informationen")
if selected_submarket != "Alle":
    submarket_view = submarkets[submarkets["sub_market"] == selected_submarket]
else:
    submarket_view = submarkets.copy()

if not submarket_view.empty:
    row = submarket_view.iloc[0]
    c1, c2 = st.columns(2)
    with c1:
        st.markdown(f"**Sub-Markt:** {row.get('sub_market', '-')}")
        st.markdown(f"**Marktgröße:** {row.get('market_size_note', '-')}")
        st.markdown(f"**Wachstum:** {row.get('growth_note', '-')}")
    with c2:
        st.markdown(f"**Top-Player:** {row.get('top_players_note', '-')}")
        st.markdown(f"**Relevanz für maxon:** {row.get('why_relevant_for_maxon', '-')}")
else:
    st.warning("Keine Sub-Markt-Informationen gefunden.")

st.subheader("Was du dazu sagen kannst")
st.write(
    "Mit diesem MVP kann ich relevante Unternehmen pro Sub-Markt strukturiert erfassen, geografisch einordnen "
    "und zentrale Marktinformationen für Business Development und Sales Engineering kompakt bereitstellen."
)

st.download_button(
    "Firmenliste als CSV herunterladen",
    data=companies.to_csv(index=False).encode("utf-8"),
    file_name="companies_updated.csv",
    mime="text/csv",
)