import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
from demo_data import init_demo_db

# ── Config page ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Superette Manager - Demo",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── CSS personnalisé ──────────────────────────────────────────────────────────
st.markdown("""
<style>
    /* Police et fond général */
    @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700&display=swap');
    html, body, [class*="css"] { font-family: 'Cairo', sans-serif; }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
    }
    [data-testid="stSidebar"] * { color: white !important; }

    /* Metric cards */
    [data-testid="metric-container"] {
        background: linear-gradient(135deg, #1e1e2e, #2d2d44);
        border: 1px solid rgba(255,255,255,0.1);
        border-radius: 15px;
        padding: 20px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.3);
    }

    /* Headers */
    h1, h2, h3 { color: #e2e8f0 !important; }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: rgba(255,255,255,0.05);
        border-radius: 10px;
        padding: 5px;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        padding: 8px 20px;
        font-weight: 600;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #667eea, #764ba2) !important;
    }

    /* Dataframe */
    .dataframe { font-size: 13px; }

    /* Badge */
    .badge-green { background:#2ecc71; color:white; padding:2px 10px; border-radius:20px; font-size:12px; }
    .badge-red   { background:#e74c3c; color:white; padding:2px 10px; border-radius:20px; font-size:12px; }
    .badge-orange{ background:#f39c12; color:white; padding:2px 10px; border-radius:20px; font-size:12px; }

    /* Demo banner */
    .demo-banner {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 12px 20px;
        border-radius: 10px;
        text-align: center;
        font-weight: 700;
        margin-bottom: 20px;
        font-size: 15px;
    }

    /* Card */
    .info-card {
        background: rgba(255,255,255,0.05);
        border: 1px solid rgba(255,255,255,0.1);
        border-radius: 12px;
        padding: 15px;
        margin: 5px 0;
    }
</style>
""", unsafe_allow_html=True)

# ── Init DB ───────────────────────────────────────────────────────────────────
@st.cache_resource
def get_db():
    return init_demo_db("demo_superette.db")

db_path = get_db()

def query(sql, params=()):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    df = pd.read_sql_query(sql, conn, params=params)
    conn.close()
    return df

def fetch_one(sql, params=()):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    row = conn.execute(sql, params).fetchone()
    conn.close()
    return dict(row) if row else {}

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='text-align:center; padding: 20px 0;'>
        <div style='font-size:50px'>🛒</div>
        <div style='font-size:20px; font-weight:700; margin-top:8px'>Superette Manager</div>
        <div style='font-size:12px; opacity:0.7; margin-top:4px'>نظام إدارة السوبرات</div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    page = st.radio(
        "Navigation",
        ["📊 Dashboard", "🛒 Caisse / Ventes", "📦 Stock & Produits", "👥 Clients", "📋 Historique"],
        label_visibility="collapsed"
    )

    st.divider()

    st.markdown("""
    <div style='font-size:12px; opacity:0.6; text-align:center; padding: 10px'>
        <b>Version Démo</b><br>
        Données fictives - Algérie 🇩🇿<br>
        <br>
        <b>Technologie:</b> Python, SQLite<br>
        <b>Interface:</b> CustomTkinter<br>
        <b>Démo web:</b> Streamlit
    </div>
    """, unsafe_allow_html=True)

# ── Banner Démo ───────────────────────────────────────────────────────────────
st.markdown("""
<div class="demo-banner">
    🎯 VERSION DÉMO — Superette Manager | نظام إدارة السوبرات الجزائرية
    &nbsp;|&nbsp; Données fictives à titre d'illustration
</div>
""", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 1 — DASHBOARD
# ═══════════════════════════════════════════════════════════════════════════════
if page == "📊 Dashboard":
    st.title("📊 Tableau de Bord — لوحة القيادة")

    today = datetime.now().strftime('%Y-%m-%d')
    yesterday = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')

    # ── KPI Cards ─────────────────────────────────────────────────────────────
    ventes_today = fetch_one("SELECT COALESCE(SUM(total),0) as v FROM sales WHERE date(date)=? AND statut!='returned'", (today,))
    ventes_hier  = fetch_one("SELECT COALESCE(SUM(total),0) as v FROM sales WHERE date(date)=? AND statut!='returned'", (yesterday,))

    # Bénéfice du jour
    benef_today = fetch_one("""
        SELECT COALESCE(SUM((si.prix_unitaire - p.prix_achat) * si.quantite), 0) as b
        FROM sale_items si
        JOIN sales s ON si.vente_id = s.id
        JOIN products p ON si.produit_id = p.id
        WHERE date(s.date)=? AND s.statut!='returned'
    """, (today,))

    nb_ventes = fetch_one("SELECT COUNT(*) as n FROM sales WHERE date(date)=?", (today,))
    dettes_clients = fetch_one("SELECT COALESCE(SUM(total_dette),0) as d FROM clients", ())
    stock_bas = fetch_one("SELECT COUNT(*) as n FROM products WHERE stock < 10 AND deleted=0", ())

    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        delta = ventes_today['v'] - ventes_hier['v']
        st.metric("💰 Ventes du jour", f"{ventes_today['v']:,.0f} DA", f"{delta:+,.0f} DA vs hier")
    with col2:
        st.metric("📈 Bénéfice du jour", f"{benef_today['b']:,.0f} DA",
                  f"{(benef_today['b']/ventes_today['v']*100):.1f}% marge" if ventes_today['v'] > 0 else "")
    with col3:
        st.metric("🛒 Transactions", f"{nb_ventes['n']}", "ventes aujourd'hui")
    with col4:
        st.metric("⚠️ Dettes clients", f"{dettes_clients['d']:,.0f} DA",
                  "à récupérer", delta_color="inverse")
    with col5:
        st.metric("📦 Stock bas", f"{stock_bas['n']} produits",
                  "< 10 unités", delta_color="inverse")

    st.divider()

    col_left, col_right = st.columns([2, 1])

    with col_left:
        # Graphique ventes 30 derniers jours
        df_ventes = query("""
            SELECT date(date) as jour, SUM(total) as total, COUNT(*) as nb
            FROM sales
            WHERE date(date) >= date('now', '-30 days') AND statut != 'returned'
            GROUP BY jour ORDER BY jour
        """)

        if not df_ventes.empty:
            fig = go.Figure()
            fig.add_trace(go.Bar(
                x=df_ventes['jour'], y=df_ventes['total'],
                name='Ventes (DA)', marker_color='#667eea',
                opacity=0.85
            ))
            fig.update_layout(
                title="📈 Évolution des ventes — 30 derniers jours",
                xaxis_title="Date",
                yaxis_title="Montant (DA)",
                template="plotly_dark",
                height=350,
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(family="Cairo"),
            )
            st.plotly_chart(fig, use_container_width=True)

    with col_right:
        # Répartition des ventes par catégorie
        df_cats = query("""
            SELECT c.nom, SUM(si.quantite * si.prix_unitaire) as ca
            FROM sale_items si
            JOIN products p ON si.produit_id = p.id
            JOIN categories c ON p.category_id = c.id
            JOIN sales s ON si.vente_id = s.id
            WHERE date(s.date) >= date('now', '-30 days')
            GROUP BY c.nom
            ORDER BY ca DESC
        """)
        if not df_cats.empty:
            fig2 = px.pie(
                df_cats, values='ca', names='nom',
                title="🏷️ Ventes par catégorie",
                color_discrete_sequence=px.colors.sequential.Plasma_r
            )
            fig2.update_layout(
                template="plotly_dark",
                height=350,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(family="Cairo"),
            )
            st.plotly_chart(fig2, use_container_width=True)

    # ── Top produits ──────────────────────────────────────────────────────────
    st.subheader("🏆 Top 10 Produits vendus (30 jours)")
    df_top = query("""
        SELECT p.nom, SUM(si.quantite) as qte_vendue,
               SUM(si.quantite * si.prix_unitaire) as ca
        FROM sale_items si
        JOIN products p ON si.produit_id = p.id
        JOIN sales s ON si.vente_id = s.id
        WHERE date(s.date) >= date('now','-30 days')
        GROUP BY p.id ORDER BY ca DESC LIMIT 10
    """)
    if not df_top.empty:
        fig3 = px.bar(df_top, x='ca', y='nom', orientation='h',
                      color='ca', color_continuous_scale='Viridis',
                      labels={'ca': 'CA (DA)', 'nom': 'Produit', 'qte_vendue': 'Quantité'},
                      title="", height=400)
        fig3.update_layout(
            template="plotly_dark",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(family="Cairo"),
            yaxis={'categoryorder': 'total ascending'}
        )
        st.plotly_chart(fig3, use_container_width=True)

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 2 — CAISSE / VENTES
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "🛒 Caisse / Ventes":
    st.title("🛒 Caisse & Ventes — الصندوق والمبيعات")

    tab1, tab2 = st.tabs(["📋 Ventes récentes", "📊 Statistiques"])

    with tab1:
        col1, col2, col3 = st.columns(3)
        with col1:
            date_filter = st.date_input("📅 Date", datetime.now())
        with col2:
            statut_filter = st.selectbox("Statut", ["Tous", "Payé", "Impayé"])
        with col3:
            st.metric("Total du jour",
                f"{query(f'SELECT COALESCE(SUM(total),0) as t FROM sales WHERE date(date)=date(\"now\")')['t'][0]:,.0f} DA")

        where = f"WHERE date(s.date) = '{date_filter}'"
        if statut_filter == "Payé":
            where += " AND s.statut = 'paye'"
        elif statut_filter == "Impayé":
            where += " AND s.statut = 'impaye'"

        df_ventes = query(f"""
            SELECT s.id, s.date, s.total,
                   s.statut,
                   COALESCE(c.nom, 'Client anonyme') as client
            FROM sales s
            LEFT JOIN clients c ON s.client_id = c.id
            {where}
            ORDER BY s.date DESC LIMIT 50
        """)

        if df_ventes.empty:
            st.info("Aucune vente pour cette date.")
        else:
            def style_statut(val):
                if val == 'paye':
                    return 'background-color: rgba(46,204,113,0.2); color: #2ecc71'
                elif val == 'impaye':
                    return 'background-color: rgba(231,76,60,0.2); color: #e74c3c'
                return ''

            df_display = df_ventes.copy()
            df_display.columns = ['N°', 'Date & Heure', 'Total (DA)', 'Statut', 'Client']
            df_display['Total (DA)'] = df_display['Total (DA)'].apply(lambda x: f"{x:,.0f} DA")
            df_display['Statut'] = df_display['Statut'].map({'paye': '✅ Payé', 'impaye': '❌ Impayé', 'returned': '↩️ Retourné'})

            st.dataframe(df_display, use_container_width=True, hide_index=True,
                        column_config={"N°": st.column_config.NumberColumn(width="small")})

            # Résumé
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Transactions", len(df_ventes))
            with col2:
                st.metric("Total", f"{df_ventes['total'].sum():,.0f} DA")
            with col3:
                payees = df_ventes[df_ventes['statut']=='paye']['total'].sum()
                st.metric("Encaissé", f"{payees:,.0f} DA")

    with tab2:
        st.subheader("📊 Analyse des ventes")

        col1, col2 = st.columns(2)

        with col1:
            # Ventes par heure
            df_heures = query("""
                SELECT strftime('%H', date) as heure, COUNT(*) as nb, SUM(total) as total
                FROM sales
                WHERE date(date) >= date('now', '-7 days')
                GROUP BY heure ORDER BY heure
            """)
            if not df_heures.empty:
                fig = px.bar(df_heures, x='heure', y='nb',
                             title="🕐 Transactions par heure (7 jours)",
                             color='total', color_continuous_scale='Blues',
                             labels={'heure': 'Heure', 'nb': 'Nb transactions'})
                fig.update_layout(template="plotly_dark", paper_bgcolor='rgba(0,0,0,0)',
                                  plot_bgcolor='rgba(0,0,0,0)', height=300)
                st.plotly_chart(fig, use_container_width=True)

        with col2:
            # Statut des ventes
            df_statut = query("""
                SELECT statut, COUNT(*) as nb, SUM(total) as total
                FROM sales WHERE date(date) >= date('now', '-30 days')
                GROUP BY statut
            """)
            if not df_statut.empty:
                df_statut['statut'] = df_statut['statut'].map(
                    {'paye': 'Payé ✅', 'impaye': 'Impayé ❌', 'returned': 'Retourné ↩️'}
                )
                fig2 = px.pie(df_statut, values='nb', names='statut',
                              title="📊 Répartition statuts (30 jours)",
                              color_discrete_map={'Payé ✅': '#2ecc71', 'Impayé ❌': '#e74c3c', 'Retourné ↩️': '#95a5a6'})
                fig2.update_layout(template="plotly_dark", paper_bgcolor='rgba(0,0,0,0)',
                                   plot_bgcolor='rgba(0,0,0,0)', height=300)
                st.plotly_chart(fig2, use_container_width=True)

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 3 — STOCK & PRODUITS
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "📦 Stock & Produits":
    st.title("📦 Gestion du Stock — إدارة المخزون")

    # KPIs stock
    total_produits = fetch_one("SELECT COUNT(*) as n FROM products WHERE deleted=0")
    valeur_stock   = fetch_one("SELECT COALESCE(SUM(prix_achat * stock), 0) as v FROM products WHERE deleted=0")
    stock_bas      = fetch_one("SELECT COUNT(*) as n FROM products WHERE stock < 10 AND deleted=0")
    rupture        = fetch_one("SELECT COUNT(*) as n FROM products WHERE stock = 0 AND deleted=0")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("📦 Total produits", total_produits['n'])
    col2.metric("💰 Valeur du stock", f"{valeur_stock['v']:,.0f} DA")
    col3.metric("⚠️ Stock bas (<10)", stock_bas['n'], delta_color="inverse")
    col4.metric("🚫 Rupture de stock", rupture['n'], delta_color="inverse")

    st.divider()

    # Filtres
    col1, col2 = st.columns([2, 1])
    with col1:
        search = st.text_input("🔍 Rechercher un produit", placeholder="Nom du produit...")
    with col2:
        cats = query("SELECT id, nom FROM categories ORDER BY nom")
        cat_options = ["Toutes les catégories"] + cats['nom'].tolist()
        cat_sel = st.selectbox("Catégorie", cat_options)

    # Requête
    where_clauses = ["p.deleted = 0"]
    params = []
    if search:
        where_clauses.append("p.nom LIKE ?")
        params.append(f"%{search}%")
    if cat_sel != "Toutes les catégories":
        where_clauses.append("c.nom = ?")
        params.append(cat_sel)

    where = "WHERE " + " AND ".join(where_clauses)

    df_prod = query(f"""
        SELECT p.id, p.nom, c.nom as categorie,
               p.prix_achat, p.prix_vente, p.stock,
               (p.prix_vente - p.prix_achat) as marge,
               (p.prix_achat * p.stock) as valeur_stock
        FROM products p
        LEFT JOIN categories c ON p.category_id = c.id
        {where}
        ORDER BY p.nom
    """, tuple(params))

    if df_prod.empty:
        st.warning("Aucun produit trouvé.")
    else:
        # Coloration selon stock
        def color_stock(val):
            if val == 0:
                return 'background-color: rgba(231,76,60,0.3)'
            elif val < 10:
                return 'background-color: rgba(243,156,18,0.3)'
            return ''

        df_display = df_prod.copy()
        df_display.columns = ['ID', 'Produit', 'Catégorie', 'Prix achat (DA)',
                               'Prix vente (DA)', 'Stock', 'Marge (DA)', 'Valeur stock (DA)']
        df_display['Prix achat (DA)'] = df_display['Prix achat (DA)'].apply(lambda x: f"{x:,.0f}")
        df_display['Prix vente (DA)'] = df_display['Prix vente (DA)'].apply(lambda x: f"{x:,.0f}")
        df_display['Marge (DA)'] = df_display['Marge (DA)'].apply(lambda x: f"{x:,.0f}")
        df_display['Valeur stock (DA)'] = df_display['Valeur stock (DA)'].apply(lambda x: f"{x:,.0f}")

        st.dataframe(
            df_display,
            use_container_width=True,
            hide_index=True,
            height=400,
            column_config={
                "Stock": st.column_config.ProgressColumn(
                    "Stock", min_value=0, max_value=200, format="%d"
                )
            }
        )

        # Graphique valeur par catégorie
        df_valcat = query("""
            SELECT c.nom, SUM(p.prix_achat * p.stock) as valeur
            FROM products p
            LEFT JOIN categories c ON p.category_id = c.id
            WHERE p.deleted = 0
            GROUP BY c.nom ORDER BY valeur DESC
        """)
        if not df_valcat.empty:
            fig = px.bar(df_valcat, x='nom', y='valeur',
                         title="💰 Valeur du stock par catégorie (DA)",
                         color='valeur', color_continuous_scale='Teal')
            fig.update_layout(template="plotly_dark", paper_bgcolor='rgba(0,0,0,0)',
                              plot_bgcolor='rgba(0,0,0,0)', height=300,
                              xaxis_title="Catégorie", yaxis_title="Valeur (DA)")
            st.plotly_chart(fig, use_container_width=True)

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 4 — CLIENTS
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "👥 Clients":
    st.title("👥 Gestion des Clients — إدارة الزبائن")

    # KPIs
    total_clients = fetch_one("SELECT COUNT(*) as n FROM clients")
    total_dettes  = fetch_one("SELECT COALESCE(SUM(total_dette),0) as d FROM clients")
    total_paye    = fetch_one("SELECT COALESCE(SUM(total_paye),0) as p FROM clients")
    clients_avec_dette = fetch_one("SELECT COUNT(*) as n FROM clients WHERE total_dette > 0")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("👥 Total clients", total_clients['n'])
    col2.metric("💸 Total dettes", f"{total_dettes['d']:,.0f} DA", delta_color="inverse")
    col3.metric("✅ Total encaissé", f"{total_paye['p']:,.0f} DA")
    col4.metric("⚠️ Clients endettés", clients_avec_dette['n'], delta_color="inverse")

    st.divider()

    df_clients = query("""
        SELECT c.id, c.nom, c.telephone,
               c.total_dette, c.total_paye,
               (SELECT COUNT(*) FROM sales s WHERE s.client_id = c.id) as nb_achats
        FROM clients c
        ORDER BY c.total_dette DESC
    """)

    col1, col2 = st.columns([3, 2])

    with col1:
        st.subheader("📋 Liste des clients")
        if not df_clients.empty:
            df_display = df_clients.copy()
            df_display.columns = ['ID', 'Nom', 'Téléphone', 'Dette (DA)', 'Total payé (DA)', 'Achats']
            df_display['Dette (DA)'] = df_display['Dette (DA)'].apply(lambda x: f"{x:,.0f}")
            df_display['Total payé (DA)'] = df_display['Total payé (DA)'].apply(lambda x: f"{x:,.0f}")

            st.dataframe(df_display, use_container_width=True, hide_index=True, height=350)

    with col2:
        st.subheader("📊 Top dettes clients")
        df_top_dette = df_clients[df_clients['total_dette'] > 0].head(8)
        if not df_top_dette.empty:
            fig = px.bar(df_top_dette, x='total_dette', y='nom', orientation='h',
                         color='total_dette', color_continuous_scale='Reds',
                         labels={'total_dette': 'Dette (DA)', 'nom': 'Client'})
            fig.update_layout(template="plotly_dark", paper_bgcolor='rgba(0,0,0,0)',
                              plot_bgcolor='rgba(0,0,0,0)', height=350,
                              yaxis={'categoryorder': 'total ascending'})
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.success("✅ Aucun client endetté !")

    # Analyse fidélité
    st.subheader("🏆 Clients les plus fidèles")
    df_fideles = query("""
        SELECT c.nom, COUNT(s.id) as nb_achats, SUM(s.total) as total_depense
        FROM clients c
        JOIN sales s ON s.client_id = c.id
        GROUP BY c.id ORDER BY total_depense DESC LIMIT 8
    """)
    if not df_fideles.empty:
        fig2 = px.bar(df_fideles, x='nom', y='total_depense',
                      title="💰 Total dépensé par client (DA)",
                      color='nb_achats', color_continuous_scale='Greens',
                      labels={'total_depense': 'Total (DA)', 'nom': 'Client', 'nb_achats': "Nb achats"})
        fig2.update_layout(template="plotly_dark", paper_bgcolor='rgba(0,0,0,0)',
                           plot_bgcolor='rgba(0,0,0,0)', height=320)
        st.plotly_chart(fig2, use_container_width=True)

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 5 — HISTORIQUE
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "📋 Historique":
    st.title("📋 Historique Complet — السجل الكامل")

    tab1, tab2, tab3 = st.tabs(["🛒 Historique ventes", "🏭 Achats fournisseurs", "💸 Dépenses"])

    with tab1:
        col1, col2 = st.columns(2)
        with col1:
            date_from = st.date_input("Du", datetime.now() - timedelta(days=30), key="hf")
        with col2:
            date_to = st.date_input("Au", datetime.now(), key="ht")

        df_hist = query(f"""
            SELECT s.id, date(s.date) as date, time(s.date) as heure,
                   s.total, s.statut,
                   COALESCE(c.nom, 'Anonyme') as client,
                   COUNT(si.id) as nb_articles
            FROM sales s
            LEFT JOIN clients c ON s.client_id = c.id
            LEFT JOIN sale_items si ON si.vente_id = s.id
            WHERE date(s.date) BETWEEN '{date_from}' AND '{date_to}'
            GROUP BY s.id
            ORDER BY s.date DESC LIMIT 100
        """)

        if not df_hist.empty:
            # Stats période
            col1, col2, col3 = st.columns(3)
            col1.metric("Transactions", len(df_hist))
            col2.metric("CA Total", f"{df_hist['total'].sum():,.0f} DA")
            col3.metric("Panier moyen", f"{df_hist['total'].mean():,.0f} DA")

            df_hist['statut'] = df_hist['statut'].map(
                {'paye': '✅ Payé', 'impaye': '❌ Impayé', 'returned': '↩️ Retourné'}
            )
            df_hist.columns = ['N°', 'Date', 'Heure', 'Total (DA)', 'Statut', 'Client', 'Articles']
            df_hist['Total (DA)'] = df_hist['Total (DA)'].apply(lambda x: f"{x:,.0f} DA")

            st.dataframe(df_hist, use_container_width=True, hide_index=True, height=400)

            # Export
            csv = df_hist.to_csv(index=False).encode('utf-8')
            st.download_button("⬇️ Exporter CSV", csv, "historique_ventes.csv", "text/csv")

    with tab2:
        df_achats = query("""
            SELECT p.id, date(p.date) as date, s.nom as fournisseur,
                   p.total, p.statut
            FROM purchases p
            JOIN suppliers s ON p.supplier_id = s.id
            ORDER BY p.date DESC
        """)

        if not df_achats.empty:
            col1, col2, col3 = st.columns(3)
            col1.metric("Total achats", f"{df_achats['total'].sum():,.0f} DA")
            col2.metric("Nb commandes", len(df_achats))
            payees = df_achats[df_achats['statut']=='paye']['total'].sum()
            col3.metric("Payé", f"{payees:,.0f} DA")

            df_achats['statut'] = df_achats['statut'].map(
                {'paye': '✅', 'impaye': '❌', 'partiel': '🔄'}
            )
            df_achats.columns = ['N°', 'Date', 'Fournisseur', 'Total (DA)', 'Statut']
            df_achats['Total (DA)'] = df_achats['Total (DA)'].apply(lambda x: f"{x:,.0f} DA")

            st.dataframe(df_achats, use_container_width=True, hide_index=True, height=350)

    with tab3:
        df_dep = query("""
            SELECT id, date(date) as date, categorie, description, montant
            FROM expenses ORDER BY date DESC
        """)

        if not df_dep.empty:
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Total dépenses", f"{df_dep['montant'].sum():,.0f} DA")
                df_dep['montant_fmt'] = df_dep['montant'].apply(lambda x: f"{x:,.0f} DA")
                df_display = df_dep[['date', 'categorie', 'description', 'montant_fmt']].copy()
                df_display.columns = ['Date', 'Catégorie', 'Description', 'Montant']
                st.dataframe(df_display, use_container_width=True, hide_index=True)

            with col2:
                fig = px.pie(df_dep, values='montant', names='categorie',
                             title="🏷️ Répartition des dépenses",
                             color_discrete_sequence=px.colors.qualitative.Set3)
                fig.update_layout(template="plotly_dark", paper_bgcolor='rgba(0,0,0,0)',
                                  height=350)
                st.plotly_chart(fig, use_container_width=True)

# ── Footer ────────────────────────────────────────────────────────────────────
st.divider()
st.markdown("""
<div style='text-align:center; opacity:0.5; font-size:12px; padding: 10px'>
    🛒 <b>Superette Manager</b> — Application de bureau Python/CustomTkinter
    &nbsp;|&nbsp; Démo Streamlit pour portfolio
    &nbsp;|&nbsp; Développé en Algérie 🇩🇿
</div>
""", unsafe_allow_html=True)
