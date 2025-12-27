from flask import Flask, jsonify
from flask_cors import CORS
from flasgger import Swagger
from app.config.settings import settings
from app.config.database import init_database, close_database
import atexit

# Créer l'application Flask
app = Flask(__name__)

# Configuration CORS
cors_origins = settings.CORS_ORIGINS if settings.CORS_ORIGINS[0] else "*"
CORS(app, 
     origins=cors_origins,
     supports_credentials=True,
     allow_headers=["*"],
     methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"])

# Configuration de l'application
app.config['DEBUG'] = settings.DEBUG
app.config['JSON_AS_ASCII'] = False  # Pour supporter les caractères français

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
        {
            "name": "Check",
            "description": "Endpoints de vérification (disponibilité téléphone, etc.)"
        },
        {
            "name": "Authentication",
            "description": "Endpoints d'authentification (inscription, connexion, refresh, logout)"
        },
        {
            "name": "Users",
            "description": "Gestion des profils utilisateurs"
        },
        {
            "name": "Salons",
            "description": "Gestion des salons de coiffure"
        },
        {
            "name": "Services",
            "description": "Gestion des services proposés par les salons"
        },
        {
            "name": "Coiffeurs",
            "description": "Gestion des coiffeurs"
        },
        {
            "name": "Reservations",
            "description": "Gestion des réservations"
        },
        {
            "name": "Payments",
            "description": "Gestion des paiements (Orange Money, MTN MoMo)"
        },
        {
            "name": "Reviews",
            "description": "Gestion des avis et notations"
        },
        {
            "name": "Notifications",
            "description": "Gestion des notifications push, SMS, email"
        },
        {
            "name": "General",
            "description": "Endpoints généraux (racine, santé)"
        }
    ]
}

# Initialiser Swagger
swagger = Swagger(app, config=swagger_config, template=swagger_template)

# ==========================================
# ÉVÉNEMENTS DE DÉMARRAGE ET D'ARRÊT
# ==========================================

def startup():
    """Initialisation au démarrage de l'application"""
    print("\n" + "="*60)
    print(f"🚀 Démarrage de {settings.APP_NAME} v{settings.APP_VERSION}")
    print("="*60)
    print(f"🌍 Environnement: {settings.ENVIRONMENT}")
    print(f"🔧 Debug Mode: {settings.DEBUG}")
    print(f"📡 Host: {settings.HOST}:{settings.PORT}")
    
    # Initialiser la connexion à la base de données
    if init_database():
        print("✅ Base de données initialisée avec succès")
    else:
        print("⚠️  Attention: La base de données n'a pas pu être initialisée")
    
    print("\n📚 Documentation Swagger disponible sur:")
    print(f"   👉 http://localhost:{settings.PORT}/docs")
    print("="*60 + "\n")

# Appeler startup immédiatement
startup()

def shutdown():
    """Nettoyage à l'arrêt de l'application"""
    print("\n👋 Arrêt de l'application...")
    close_database()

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
    produces:
      - application/json
    responses:
      200:
        description: Informations de base sur l'API
        schema:
          type: object
          properties:
            message:
              type: string
              example: "Bienvenue sur SalonGo API"
            version:
              type: string
              example: "1.0.0"
            status:
              type: string
              example: "running"
            environment:
              type: string
              example: "development"
            documentation:
              type: string
              example: "http://localhost:8000/docs"
    """
    return jsonify({
        "message": f"Bienvenue sur {settings.APP_NAME}",
        "version": settings.APP_VERSION,
        "status": "running",
        "environment": settings.ENVIRONMENT,
        "documentation": f"http://localhost:{settings.PORT}/docs"
    })

@app.route('/health')
def health_check():
    """
    Vérification de l'état de santé de l'API
    ---
    tags:
      - General
    produces:
      - application/json
    responses:
      200:
        description: État de santé de l'API
        schema:
          type: object
          properties:
            status:
              type: string
              example: "healthy"
            database:
              type: string
              example: "connected"
            version:
              type: string
              example: "1.0.0"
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
    """Gestionnaire d'erreur 404"""
    return jsonify({
        "error": "Route non trouvée",
        "message": "L'endpoint demandé n'existe pas"
    }), 404

@app.errorhandler(500)
def internal_error(error):
    """Gestionnaire d'erreur 500"""
    return jsonify({
        "error": "Erreur interne du serveur",
        "message": "Une erreur s'est produite lors du traitement de votre requête"
    }), 500

@app.errorhandler(400)
def bad_request(error):
    """Gestionnaire d'erreur 400"""
    return jsonify({
        "error": "Requête invalide",
        "message": "Les données envoyées sont incorrectes"
    }), 400

# ==========================================
# ENREGISTREMENT DES BLUEPRINTS (ROUTES)
# ==========================================

from app.routes import auth, check

app.register_blueprint(auth.bp, url_prefix="/api/v1/auth")
app.register_blueprint(check.bp, url_prefix="/api/v1/check")

# TODO: Ajouter d'autres routes
# from app.routes import salons, reservations, payments
# app.register_blueprint(salons.bp, url_prefix="/api/v1/salons")
# app.register_blueprint(reservations.bp, url_prefix="/api/v1/reservations")
# app.register_blueprint(payments.bp, url_prefix="/api/v1/payments")

# ==========================================
# LANCEMENT DE L'APPLICATION
# ==========================================

if __name__ == "__main__":
    app.run(
        host=settings.HOST,
        port=settings.PORT,
        debug=settings.DEBUG
    )
