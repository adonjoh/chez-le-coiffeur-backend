from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config.settings import settings
from app.config.database import init_database, close_database

# Créer l'application FastAPI
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="API Backend pour l'application de réservation de salons de coiffure",
    debug=settings.DEBUG
)

# Configuration CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS if settings.CORS_ORIGINS[0] else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Événements de démarrage et d'arrêt
@app.on_event("startup")
async def startup_event():
    """Initialisation au démarrage de l'application"""
    print(f"🚀 Démarrage de {settings.APP_NAME} v{settings.APP_VERSION}")
    print(f"🌍 Environnement: {settings.ENVIRONMENT}")
    
    # Initialiser la connexion à la base de données
    if init_database():
        print("✅ Base de données initialisée avec succès")
    else:
        print("⚠️ Attention: La base de données n'a pas pu être initialisée")

@app.on_event("shutdown")
async def shutdown_event():
    """Nettoyage à l'arrêt de l'application"""
    print("👋 Arrêt de l'application...")
    close_database()

# Routes de base
@app.get("/")
async def root():
    """Route racine - Vérification de l'API"""
    return {
        "message": f"Bienvenue sur {settings.APP_NAME}",
        "version": settings.APP_VERSION,
        "status": "running",
        "environment": settings.ENVIRONMENT
    }

@app.get("/health")
async def health_check():
    """Vérification de l'état de santé de l'API"""
    return {
        "status": "healthy",
        "database": "connected",
        "version": settings.APP_VERSION
    }

# TODO: Importer et inclure les routes
# from app.routes import auth, users, salons, reservations
# app.include_router(auth.router, prefix="/api/v1/auth", tags=["Authentication"])
# app.include_router(users.router, prefix="/api/v1/users", tags=["Users"])
# app.include_router(salons.router, prefix="/api/v1/salons", tags=["Salons"])
# app.include_router(reservations.router, prefix="/api/v1/reservations", tags=["Reservations"])

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )