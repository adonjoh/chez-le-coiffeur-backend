# 💈 SalonGo Backend API

API Backend pour l'application mobile de réservation de salons de coiffure.

## 🚀 Technologies

- **Framework**: FastAPI
- **Base de données**: MySQL
- **Authentification**: JWT
- **Paiement**: Orange Money, MTN Mobile Money
- **SMS/OTP**: Twilio / Africa's Talking

## 📋 Prérequis

- Python 3.11+
- MySQL 8.0+
- Compte Hostinger (pour la base de données)

## ⚙️ Installation

### 1. Cloner le repository

```bash
git clone https://github.com/votre-username/chez-le-coiffeur-backend.git
cd chez-le-coiffeur-backend
```

### 2. Créer un environnement virtuel

```bash
python -m venv venv
```

### 3. Activer l'environnement virtuel

**Windows:**
```bash
venv\Scripts\activate
```

**Mac/Linux:**
```bash
source venv/bin/activate
```

### 4. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 5. Configuration

Copiez le fichier `.env.example` vers `.env` et remplissez vos informations:

```bash
cp .env.example .env
```

Éditez `.env` avec vos vraies informations:
- Identifiants MySQL (Hostinger)
- Clés API SMS/Paiement
- JWT Secret

### 6. Créer la base de données

Connectez-vous à phpMyAdmin (Hostinger) et exécutez le script SQL fourni dans `database/schema.sql`

## 🏃 Démarrage

```bash
python -m app.main
```

ou avec uvicorn directement:

```bash
uvicorn app.main:app --reload
```

L'API sera accessible sur: `http://localhost:8000`

## 📚 Documentation

Une fois l'application lancée, la documentation interactive est disponible sur:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🧪 Tests

```bash
pytest
```

## 📂 Structure du projet

```
chez-le-coiffeur-backend/
├── app/
│   ├── config/          # Configuration (DB, settings)
│   ├── models/          # Modèles de données
│   ├── routes/          # Routes/endpoints API
│   ├── schemas/         # Schémas Pydantic
│   ├── utils/           # Utilitaires (JWT, SMS, etc.)
│   └── main.py          # Point d'entrée
├── venv/                # Environnement virtuel
├── .env                 # Variables d'environnement (SECRET)
├── .env.example         # Template de configuration
├── .gitignore
├── requirements.txt     # Dépendances Python
└── README.md
```

## 🤝 Contribution

1. Créez une branche feature (`git checkout -b feature/AmazingFeature`)
2. Committez vos changements (`git commit -m 'Add some AmazingFeature'`)
3. Pushez vers la branche (`git push origin feature/AmazingFeature`)
4. Ouvrez une Pull Request

## 📝 License

Ce projet est sous licence privée - voir le fichier LICENSE pour plus de détails.

## 👥 Équipe

- Backend Team - [@votre-team]

## 📞 Contact

Pour toute question: Adonjoh657@gmail.com