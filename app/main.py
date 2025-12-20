from flask import Flask, jsonify
from flask_cors import CORS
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

# Initialisation au démarrage
def startup():
    """Initialisation au démarrage de l'application"""
    print(f"🚀 Démarrage de {settings.APP_NAME} v{settings.APP_VERSION}")
    print(f"🌍 Environnement: {settings.ENVIRONMENT}")
    
    # Initialiser la connexion à la base de données
    if init_database():
        print("✅ Base de données initialisée avec succès")
    else:
        print("⚠️ Attention: La base de données n'a pas pu être initialisée")

# Appeler startup immédiatement
startup()

# Nettoyage à l'arrêt
def shutdown():
    """Nettoyage à l'arrêt de l'application"""
    print("👋 Arrêt de l'application...")
    close_database()

atexit.register(shutdown)

# Routes de base
@app.route('/')
def root():
    """Route racine - Vérification de l'API"""
    return jsonify({
        "message": f"Bienvenue sur {settings.APP_NAME}",
        "version": settings.APP_VERSION,
        "status": "running",
        "environment": settings.ENVIRONMENT
    })

@app.route('/health')
def health_check():
    """Vérification de l'état de santé de l'API"""
    return jsonify({
        "status": "healthy",
        "database": "connected",
        "version": settings.APP_VERSION
    })

# Gestionnaire d'erreurs
@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Route non trouvée"}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({"error": "Erreur interne du serveur"}), 500

# TODO: Importer et enregistrer les blueprints
# from app.routes import auth, users, salons, reservations
# app.register_blueprint(auth.bp, url_prefix="/api/v1/auth")
# app.register_blueprint(users.bp, url_prefix="/api/v1/users")
# app.register_blueprint(salons.bp, url_prefix="/api/v1/salons")
# app.register_blueprint(reservations.bp, url_prefix="/api/v1/reservations")

if __name__ == "__main__":
    app.run(
        host=settings.HOST,
        port=settings.PORT,
        debug=settings.DEBUG
    )