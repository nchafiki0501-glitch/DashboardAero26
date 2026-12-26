"""DashboardAero26 : dashboard aéronautique avec page de connexion."""

# ===== Identifiants de connexion (modifiables ici) =====
USERNAME = "CHAFIKI NADA"
PASSWORD = "AMAL2007"

from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from streamlit import config

# ===== Configuration de la page =====
st.set_page_config(page_title="DashboardAero26", page_icon="✈️", layout="wide")

# Couleurs du thème aviation
NUIT, CIEL, ORANGE = "#0B1F3A", "#38A3E0", "#FF8A1F"
PALETTE = [CIEL, ORANGE, "#1D4E89", "#7FD0F5", "#FFB866", "#5B6B82"]

# Thème défini ici pour éviter un dossier .streamlit
for option, valeur in {
    "theme.base": "light",
    "theme.primaryColor": ORANGE,
    "theme.backgroundColor": "#F3F7FB",
    "theme.textColor": NUIT,
    "theme.sidebar.backgroundColor": NUIT,
    "theme.sidebar.secondaryBackgroundColor": "#17345C",
    "theme.sidebar.textColor": "#FFFFFF",
}.items():
    if config.get_option(option) != valeur:
        config.set_option(option, valeur)

# ===== Style CSS =====
st.markdown(f"""
<style>
.bandeau {{
    background: linear-gradient(120deg, {NUIT} 55%, #1D4E89);
    border-bottom: 4px solid {ORANGE}; border-radius: 16px;
    padding: 22px 28px; margin-bottom: 18px; color: white;
}}
.bandeau h1 {{ color: white; margin: 0; padding: 0; font-size: 2rem; }}
.bandeau p {{ margin: 6px 0 0; color: #BFE3F8; }}
.grille {{
    display: grid; gap: 14px; margin-bottom: 20px;
    grid-template-columns: repeat(6, minmax(0, 1fr));
}}
@media (max-width: 1100px) {{ .grille {{ grid-template-columns: repeat(3, 1fr); }} }}
@media (max-width: 640px) {{ .grille {{ grid-template-columns: repeat(2, 1fr); }} }}
.carte {{
    background: linear-gradient(145deg, {NUIT}, #1D6FB0);
    border-top: 4px solid {ORANGE}; border-radius: 14px;
    padding: 16px; color: white;
    box-shadow: 0 8px 20px rgba(11, 31, 58, .25);
}}
.carte span {{ font-size: .85rem; color: #BFE3F8; }}
.carte strong {{ display: block; font-size: 1.6rem; margin-top: 4px; }}
</style>
""", unsafe_allow_html=True)


def bandeau(titre, sous_titre):
    """Affiche le titre dans un bandeau bleu nuit."""
    st.markdown(f'<div class="bandeau"><h1>{titre}</h1><p>{sous_titre}</p></div>',
                unsafe_allow_html=True)


# ===== Page de connexion =====
def page_connexion():
    _, centre, _ = st.columns([1, 1.3, 1])
    with centre:
        bandeau("✈️ DashboardAero26", "Connectez-vous pour accéder au tableau de bord")
        with st.form("connexion"):
            utilisateur = st.text_input("Nom d'utilisateur")
            mot_de_passe = st.text_input("Mot de passe", type="password")
            valider = st.form_submit_button("Se connecter", type="primary", width="stretch")
        if valider:
            if utilisateur.strip() == USERNAME and mot_de_passe == PASSWORD:
                st.session_state["connecte"] = True
                st.rerun()
            else:
                st.error("Nom d'utilisateur ou mot de passe incorrect.")


# Tant que l'utilisateur n'est pas connecté, on s'arrête ici
if not st.session_state.get("connecte", False):
    page_connexion()
    st.stop()


# ===== Chargement des données (gardé en mémoire) =====
@st.cache_data
def charger_donnees():
    df = pd.read_csv(Path(__file__).parent / "flights_aero.csv")
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["route"] = df["origin"] + " → " + df["destination"]
    return df


df = charger_donnees()

# ===== Barre latérale : filtres et déconnexion =====
with st.sidebar:
    st.header("Filtres")
    date_min, date_max = df["date"].min().date(), df["date"].max().date()
    periode = st.date_input("Période", (date_min, date_max),
                            min_value=date_min, max_value=date_max, format="DD/MM/YYYY")

    def choix(titre, colonne):
        options = sorted(df[colonne].dropna().unique())
        return st.multiselect(titre, options, default=options)

    compagnies = choix("Compagnies", "airline")
    avions = choix("Types d'avion", "aircraft_type")
    departs = choix("Aéroports de départ", "origin")

    if st.button("Se déconnecter", width="stretch"):
        st.session_state["connecte"] = False
        st.rerun()

# Pendant la sélection, la période peut ne contenir qu'une seule date
if len(periode) != 2:
    st.info("Choisissez une date de fin dans la barre latérale.")
    st.stop()

debut, fin = pd.to_datetime(periode[0]), pd.to_datetime(periode[1])
data = df[
    df["date"].between(debut, fin)
    & df["airline"].isin(compagnies)
    & df["aircraft_type"].isin(avions)
    & df["origin"].isin(departs)
]

bandeau("✈️ DashboardAero26",
        f"Analyse des vols du {debut:%d/%m/%Y} au {fin:%d/%m/%Y}")

if data.empty:
    st.warning("Aucun vol ne correspond. Élargissez les filtres.")
    st.stop()


# ===== Cartes KPI =====
def nombre(valeur, decimales=0):
    """Format français : espace pour les milliers, virgule pour les décimales."""
    return f"{valeur:,.{decimales}f}".replace(",", " ").replace(".", ",")


kpis = {
    "Nombre de vols": nombre(len(data)),
    "Retard moyen": f"{nombre(data['delay_min'].mean(), 1)} min",
    "Carburant moyen": f"{nombre(data['fuel_burn_kg'].mean())} kg",
    "CO₂ total": f"{nombre(data['co2_kg'].sum() / 1000)} t",
    "Load factor moyen": f"{nombre(data['load_factor'].mean() * 100, 1)} %",
    "Passagers moyens": nombre(data["passengers"].mean()),
}
cartes = "".join(f'<div class="carte"><span>{titre}</span><strong>{valeur}</strong></div>'
                 for titre, valeur in kpis.items())
st.markdown(f'<div class="grille">{cartes}</div>', unsafe_allow_html=True)

# Noms français des colonnes pour les graphiques
NOMS = {
    "date": "Date", "delay_min": "Retard (min)", "airline": "Compagnie",
    "count": "Nombre de vols", "route": "Route", "aircraft_type": "Type d'avion",
    "distance_km": "Distance (km)", "fuel_burn_kg": "Carburant (kg)",
    "co2_kg": "CO₂ (kg)",
}


def afficher(fig, titre, hauteur=420):
    """Applique le même style à tous les graphiques puis les affiche."""
    fig.update_layout(
        title=titre, height=hauteur, template="plotly_white",
        paper_bgcolor="white", plot_bgcolor="white", font_color=NUIT,
        margin=dict(l=20, r=20, t=60, b=20), separators=", ",
    )
    with st.container(border=True):
        st.plotly_chart(fig, width="stretch", theme=None)


onglets = st.tabs(["Vue d'ensemble", "Routes & compagnies", "Flotte",
                   "Carburant & CO₂", "Carte des flux", "Données"])

# ----- 1. Vue d'ensemble -----
with onglets[0]:
    par_jour = data.groupby("date", as_index=False)["delay_min"].mean()
    fig = px.line(par_jour, x="date", y="delay_min", labels=NOMS,
                  color_discrete_sequence=[CIEL])
    afficher(fig, "Retard moyen par jour")

    par_cie = (data.groupby("airline", as_index=False)["delay_min"].mean()
                   .sort_values("delay_min", ascending=False))
    fig = px.bar(par_cie, x="airline", y="delay_min", labels=NOMS,
                 color_discrete_sequence=[ORANGE])
    afficher(fig, "Retard moyen par compagnie")

# ----- 2. Routes & compagnies -----
with onglets[1]:
    gauche, droite = st.columns(2)
    with gauche:
        top = data["route"].value_counts().head(10).reset_index()
        fig = px.bar(top, x="count", y="route", orientation="h", labels=NOMS,
                     color_discrete_sequence=[CIEL])
        fig.update_yaxes(autorange="reversed")  # la route n°1 en haut
        afficher(fig, "Top 10 des routes")
    with droite:
        fig = px.box(data, x="delay_min", y="airline", labels=NOMS,
                     color_discrete_sequence=[NUIT])
        afficher(fig, "Distribution des retards par compagnie")

# ----- 3. Flotte -----
with onglets[2]:
    gauche, droite = st.columns(2)
    with gauche:
        flotte = data["aircraft_type"].value_counts().reset_index()
        fig = px.pie(flotte, names="aircraft_type", values="count", hole=0.45,
                     labels=NOMS, color_discrete_sequence=PALETTE)
        afficher(fig, "Répartition des vols par type d'avion")
    with droite:
        fig = px.histogram(data, x="delay_min", nbins=30, labels=NOMS,
                           color_discrete_sequence=[CIEL])
        fig.update_layout(yaxis_title="Nombre de vols", bargap=0.05)
        afficher(fig, "Distribution des retards")

# ----- 4. Carburant & CO₂ -----
with onglets[3]:
    gauche, droite = st.columns(2)
    with gauche:
        fig = px.scatter(data, x="distance_km", y="fuel_burn_kg", color="airline",
                         opacity=0.75, labels=NOMS, color_discrete_sequence=PALETTE)
        afficher(fig, "Distance et consommation de carburant")
    with droite:
        fig = px.scatter(data, x="distance_km", y="co2_kg", color="aircraft_type",
                         opacity=0.75, labels=NOMS, color_discrete_sequence=PALETTE)
        afficher(fig, "Distance et émissions de CO₂")

    colonnes = {
        "distance_km": "Distance", "duration_min": "Durée", "delay_min": "Retard",
        "cruise_altitude_ft": "Altitude", "cruise_speed_kts": "Vitesse",
        "fuel_burn_kg": "Carburant", "co2_kg": "CO₂",
        "load_factor": "Load factor", "passengers": "Passagers",
    }
    corr = data[list(colonnes)].rename(columns=colonnes).corr()
    fig = px.imshow(corr, text_auto=".2f", zmin=-1, zmax=1, aspect="auto",
                    color_continuous_scale=[ORANGE, "#FFFFFF", "#1D4E89"])
    afficher(fig, "Matrice de corrélation", 520)

# ----- 5. Carte des flux -----
AEROPORTS = {  # code : (latitude, longitude)
    "CMN": (33.3675, -7.5897), "RAK": (31.6069, -8.0363),
    "TNG": (35.7269, -5.9169), "AGA": (30.3250, -9.4131),
    "ORY": (48.7233, 2.3794), "MAD": (40.4722, -3.5608),
    "LHR": (51.4700, -0.4543), "IST": (41.2603, 28.7420),
}


def style_carte(fig):
    fig.update_geos(
        projection_type="mercator", lataxis_range=[25, 56], lonaxis_range=[-18, 35],
        showland=True, landcolor="#E8EEF5", showocean=True, oceancolor="#D6EEFB",
        showcountries=True, countrycolor="#9FB3C8",
    )


with onglets[4]:
    flux = data.groupby(["origin", "destination"]).size().reset_index(name="count")
    flux = flux.sort_values("count", ascending=False)

    carte = go.Figure()
    for ligne in flux.itertuples():
        if ligne.origin in AEROPORTS and ligne.destination in AEROPORTS:
            (lat1, lon1), (lat2, lon2) = AEROPORTS[ligne.origin], AEROPORTS[ligne.destination]
            carte.add_trace(go.Scattergeo(
                lat=[lat1, lat2], lon=[lon1, lon2], mode="lines", opacity=0.45,
                line=dict(width=0.5 + ligne.count / flux["count"].max() * 3, color=CIEL),
                hoverinfo="skip",
            ))
    carte.add_trace(go.Scattergeo(
        lat=[c[0] for c in AEROPORTS.values()], lon=[c[1] for c in AEROPORTS.values()],
        text=list(AEROPORTS), mode="markers+text", textposition="top center",
        marker=dict(size=11, color=ORANGE), hoverinfo="text",
    ))
    style_carte(carte)
    carte.update_layout(showlegend=False)
    afficher(carte, "Flux entre les aéroports", 600)

    st.subheader("Top 10 des flux")
    st.dataframe(flux.head(10).rename(columns={
        "origin": "Départ", "destination": "Arrivée", "count": "Vols"}),
        hide_index=True, width="stretch")

    positions = px.scatter_geo(data, lat="lat", lon="lon", hover_name="flight_id",
                               opacity=0.6, color_discrete_sequence=[NUIT])
    style_carte(positions)
    afficher(positions, "Positions géographiques des vols", 500)

# ----- 6. Données -----
with onglets[5]:
    st.write(f"**{len(data)} vols** et {data.shape[1]} colonnes après filtrage.")
    st.dataframe(data, hide_index=True, width="stretch",
                 column_config={"date": st.column_config.DateColumn(format="DD/MM/YYYY")})
    st.download_button(
        "Télécharger le CSV filtré",
        data.to_csv(index=False).encode("utf-8-sig"),  # utf-8-sig : accents corrects dans Excel
        file_name="vols_filtres.csv", mime="text/csv", type="primary",
    )

    with st.expander("Statistiques descriptives"):
        st.dataframe(data.describe(include="number").T, width="stretch")
    with st.expander("Types de colonnes et valeurs manquantes"):
        st.dataframe(pd.DataFrame({"Type": data.dtypes.astype(str),
                                   "Valeurs manquantes": data.isna().sum()}),
                     width="stretch")
    with st.expander("Nombre de vols par compagnie et par type d'avion"):
        a, b = st.columns(2)
        a.dataframe(data["airline"].value_counts(), width="stretch")
        b.dataframe(data["aircraft_type"].value_counts(), width="stretch")
