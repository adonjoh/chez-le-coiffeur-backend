import atexit
import os
from flask import Flask, jsonify
from flask_cors import CORS
from flasgger import Swagger
from app.config.settings import settings
from app.config.database import init_database, close_database

# ==========================================
# CRÉER L'APPLICATION FLASK
# ==========================================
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
        "description": "API Backend pour l'application SalonGo",
        "version": settings.APP_VERSION,
        "contact": {"name": "SalonGo Team", "email": "contact@salongo.com"},
        "termsOfService": "https://salongo.com/terms"
    },
    "basePath": "/",
    "schemes": ["https", "http"],  # HTTPS en premier pour la production
    "securityDefinitions": {
        "Bearer": {
            "type": "apiKey",
            "name": "Authorization",
            "in": "header",
            "description": "JWT Authorization header. Format: 'Bearer {token}'"
        }
    }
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

# Initialiser au démarrage (pour Gunicorn)
startup()
atexit.register(shutdown)

# ==========================================
# ROUTES DE BASE
# ==========================================
@app.route('/')
def root():
    """
    Page d'accueil de l'API
    ---
    tags:
      - General
    responses:
      200:
        description: Informations de base sur l'API
    """
    return jsonify({
        "message": f"Bienvenue sur {settings.APP_NAME}",
        "version": settings.APP_VERSION,
        "status": "running",
        "environment": settings.ENVIRONMENT,
        "documentation": "/docs"
    })

@app.route('/health')
def health_check():
    """
    Vérification de l'état de santé de l'API
    ---
    tags:
      - General
    responses:
      200:
        description: État de santé de l'API
    """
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

# Routes d'authentification
from app.routes import auth
app.register_blueprint(auth.bp, url_prefix="/api/v1/auth")

# Routes de debug (TEMPORAIRE - à supprimer en production)
from app.routes import debug
app.register_blueprint(debug.bp, url_prefix="/api/v1")

# TODO: Ajouter d'autres blueprints
# from app.routes import salons, reservations, payments
# app.register_blueprint(salons.bp, url_prefix="/api/v1/salons")
# app.register_blueprint(reservations.bp, url_prefix="/api/v1/reservations")
# app.register_blueprint(payments.bp, url_prefix="/api/v1/payments")

# ==========================================
# DÉVELOPPEMENT LOCAL UNIQUEMENT
# ==========================================
if __name__ == "__main__":
    # Cette partie ne s'exécute QUE en développement local
    # En production, Gunicorn gère l'exécution
    app.run(host=settings.HOST, port=settings.PORT, debug=settings.DEBUG)