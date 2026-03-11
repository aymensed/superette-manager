# 🛒 Superette Manager

> **نظام إدارة متكامل للسوبرات الجزائرية**  
> Application de gestion complète pour supérettes — Algérie 🇩🇿

---

## 🎯 Aperçu

**Superette Manager** est une application de bureau développée en **Python** pour la gestion complète d'une supérette algérienne. Cette démo web illustre les fonctionnalités principales.

🔗 **[👉 Voir la démo en ligne](https://votre-lien-streamlit.streamlit.app)**

---

## ✨ Fonctionnalités

| Module | Description |
|--------|-------------|
| 📊 **Dashboard** | Statistiques temps réel, KPIs, graphiques |
| 🛒 **Caisse** | Vente rapide, scan code-barres, gestion des paiements |
| 📦 **Stock** | Gestion des produits, alertes, lots & dates d'expiration |
| 👥 **Clients** | Gestion des dettes, historique, fidélité |
| 🏭 **Achats** | Bons de commande fournisseurs, suivi des dettes |
| 📋 **Historique** | Journal complet, export CSV |
| 🏦 **Caisse journalière** | Sessions, clôture, écarts |

---

## 🛠️ Technologies

- **Langage** : Python 3.11+
- **Interface bureau** : CustomTkinter (dark/light mode)
- **Base de données** : SQLite (locale, sans serveur)
- **Démo web** : Streamlit + Plotly
- **Architecture** : MVC, lazy loading, connexion persistante

---

## 🚀 Installation (Application Bureau)

```bash
# 1. Cloner le projet
git clone https://github.com/votre-username/superette-manager.git
cd superette-manager

# 2. Installer les dépendances
pip install customtkinter pillow

# 3. Lancer l'application
python main.py
```

**Identifiants démo :** `admin` / `admin`

---

## 📸 Captures d'écran

> Interface bureau CustomTkinter — Mode sombre

*[Ajouter vos screenshots ici]*

---

## 📁 Structure du projet

```
superette-manager/
├── main.py              # Point d'entrée
├── database.py          # Couche données SQLite
├── views/
│   ├── login_view.py
│   ├── dashboard_view.py
│   ├── caisse_view.py
│   ├── produits_view.py
│   ├── clients_view.py
│   ├── achats_view.py
│   └── historique_view.py
└── demo/                # Version Streamlit (portfolio)
    ├── app.py
    ├── demo_data.py
    └── requirements.txt
```

---

## 👨‍💻 Développeur

Développé avec ❤️ en Algérie 🇩🇿

---

*⚠️ Le code source complet est disponible sur demande.*
