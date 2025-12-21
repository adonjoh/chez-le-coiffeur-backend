from flask import Flask, jsonify
from flask_cors import CORS
from flasgger import Swagger
from app.config.settings import settings
from app.config.database import init_database, close_database

# Créer l'application Flask
app = Flask(__name__)

# ==========================================
# CONFIGURATION CORS
# ==========================================
cors_origins = settings.CORS_ORIGINS if settings.CORS_ORIGINS else "*"
CORS(
    app,
    origins=cors_origins,
    supports_credentials=True,
    allow_headers=["*"],
    methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"]
)

# ==========================================
# CONFIGURATION FLASK
# ==========================================
app.config['DEBUG'] = settings.DEBUG
app.config['JSON_AS_ASCII'] = False  # Support caractères français

# ==========================================
# CONFIGURATION SWAGGER
# ==========================================
swagger_config = {
    "headers": [],
    "specs": [
        {
            "endpoint": 'apispec',
            "route": '/apispec.json',
            "rule_filter": lambda rule: True,
            "model_filter": lambda tag: True,
        }
    ],
    "static_url_path": "/flasgger_static",
    "swagger_ui": True,
    "specs_route": "/docs"
}

swagger_template = {
    "swagger": "2.0",
    "info": {
        "title": settings.APP_NAME,
        "description": "API Backend pour l'application de réservation de salons de coiffure SalonGo",
        "version": settings.APP_VERSION,
        "contact": {
            "name": "SalonGo Team",
            "email": "contact@salongo.com"
        },
        "termsOfService": "https://salongo.com/terms"
    },
    "basePath": "/",
    "schemes": ["http", "https"],
    "securityDefinitions": {
        "Bearer": {
            "type": "apiKey",
            "name": "Authorization",
            "in": "header",
            "description": "JWT Authorization header. Format: 'Bearer {token}'"
        }
    },
    "tags": [
        {"name": "Authentication", "description": "Endpoints d'authentification"},
        {"name": "Users", "description": "Gestion des profils utilisateurs"},
        {"name": "Salons", "description": "Gestion des salons"},
        {"name": "Services", "description": "Gestion des services"},
        {"name": "Coiffeurs", "description": "Gestion des coiffeurs"},
        {"name": "Reservations", "description": "Gestion des réservations"},
        {"name": "Payments", "description": "Gestion des paiements"},
        {"name": "Reviews", "description": "Gestion des avis"},
        {"name": "Notifications", "description": "Gestion des notifications"},
        {"name": "General", "description": "Endpoints généraux"}
    ]
}

swagger = Swagger(app, config=swagger_config, template=swagger_template)

# ==========================================
# FONCTIONS DE DÉMARRAGE ET ARRÊT
# ==========================================
def startup():
    """Initialisation au démarrage de l'application"""
    print("\n" + "="*60)
    print(f"🚀 Démarrage de {settings.APP_NAME} v{settings.APP_VERSION}")
    print("="*60)
    print(f"🌍 Environnement: {settings.ENVIRONMENT}")
    print(f"🔧 Debug Mode: {settings.DEBUG}")
    
    # Initialiser la connexion à la base de données
    if init_database():
        print("✅ Base de données initialisée avec succès")
    else:
        print("⚠️ Base de données non initialisée")
    
    print("\n📚 Documentation Swagger disponible sur: /docs")
    print("="*60 + "\n")

def shutdown():
    """Nettoyage à l'arrêt de l'application"""
    print("\n👋 Arrêt de l'application...")
    close_database()

import atexit
atexit.register(shutdown)

# Exécuter startup une seule fois avant la première requête
@app.before_first_request
def on_startup():
    startup()

# ==========================================
# ROUTES DE BASE
# ==========================================
@app.route('/')
def root():
    return jsonify({
        "message": f"Bienvenue sur {settings.APP_NAME}",
        "version": settings.APP_VERSION,
        "status": "running",
        "environment": settings.ENVIRONMENT,
        "documentation": "/docs"
    })

@app.route('/health')
def health_check():
    return jsonify({
        "status": "healthy",
        "database": "connected",
        "version": settings.APP_VERSION
    })

# ==========================================
# GESTIONNAIRES D'ERREURS
# ==========================================
@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Route non trouvée", "message": "L'endpoint demandé n'existe pas"}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({"error": "Erreur interne du serveur", "message": "Une erreur s'est produite"}), 500

@app.errorhandler(400)
def bad_request(error):
    return jsonify({"error": "Requête invalide", "message": "Données envoyées incorrectes"}), 400

# ==========================================
# ENREGISTREMENT DES BLUEPRINTS
# ==========================================
from app.routes import auth
app.register_blueprint(auth.bp, url_prefix="/api/v1/auth")

# TODO: Ajouter d'autres blueprints comme salons, reservations, payments, etc.

# ==========================================
# DÉVELOPPEMENT LOCAL
# ==========================================
if __name__ == "__main__":
    app.run(host=settings.HOST, port=settings.PORT, debug=settings.DEBUG)
