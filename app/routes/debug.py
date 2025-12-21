"""
Routes de debug TEMPORAIRES pour diagnostiquer la connexion DB
⚠️ À SUPPRIMER EN PRODUCTION !
"""

from flask import Blueprint, jsonify
from app.config.settings import settings
import socket
import pymysql

bp = Blueprint('debug', __name__)

@bp.route('/debug/db', methods=['GET'])
def debug_db():
    """
    Endpoint de debug pour tester la connexion MySQL
    ⚠️ À SUPPRIMER APRÈS RÉSOLUTION DU PROBLÈME !
    ---
    tags:
      - Debug
    responses:
      200:
        description: Informations de debug sur la connexion DB
    """
    try:
        # Test 1 : Résolution DNS
        try:
            ip = socket.gethostbyname(settings.DB_HOST)
            dns_status = f"✅ Résolu : {ip}"
        except socket.gaierror as e:
            ip = None
            dns_status = f"❌ Erreur DNS : {str(e)}"
        
        # Test 2 : Connexion MySQL
        try:
            conn = pymysql.connect(
                host=settings.DB_HOST,
                port=settings.DB_PORT,
                user=settings.DB_USER,
                password=settings.DB_PASSWORD,
                database=settings.DB_NAME,
                connect_timeout=10
            )
            
            # Test une requête simple
            cursor = conn.cursor()
            cursor.execute("SELECT VERSION()")
            version = cursor.fetchone()
            
            conn.close()
            mysql_status = f"✅ Connexion MySQL réussie - Version: {version}"
        except Exception as e:
            mysql_status = f"❌ Erreur MySQL : {str(e)}"
        
        return jsonify({
            "db_config": {
                "host": settings.DB_HOST,
                "port": settings.DB_PORT,
                "database": settings.DB_NAME,
                "user": settings.DB_USER,
                "has_password": bool(settings.DB_PASSWORD)
                # NE JAMAIS afficher le password !
            },
            "dns_resolution": {
                "hostname": settings.DB_HOST,
                "ip_address": ip,
                "status": dns_status
            },
            "mysql_connection": {
                "status": mysql_status
            },
            "environment": {
                "env": settings.ENVIRONMENT,
                "debug": settings.DEBUG
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            "error": "Exception dans le debug",
            "message": str(e)
        }), 500

@bp.route('/debug/env', methods=['GET'])
def debug_env():
    """
    Vérifier les variables d'environnement
    ⚠️ À SUPPRIMER EN PRODUCTION !
    ---
    tags:
      - Debug
    responses:
      200:
        description: Variables d'environnement (sans secrets)
    """
    return jsonify({
        "app": {
            "name": settings.APP_NAME,
            "version": settings.APP_VERSION,
            "environment": settings.ENVIRONMENT,
            "debug": settings.DEBUG,
            "host": settings.HOST,
            "port": settings.PORT
        },
        "database": {
            "host": settings.DB_HOST,
            "port": settings.DB_PORT,
            "name": settings.DB_NAME,
            "user": settings.DB_USER,
            "has_password": bool(settings.DB_PASSWORD),
            "password_length": len(settings.DB_PASSWORD) if settings.DB_PASSWORD else 0
        },
        "jwt": {
            "algorithm": settings.JWT_ALGORITHM,
            "has_secret": bool(settings.JWT_SECRET_KEY),
            "token_expire_minutes": settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES
        },
        "cors": {
            "origins": settings.CORS_ORIGINS
        }
    }), 200

@bp.route('/debug/network', methods=['GET'])
def debug_network():
    """
    Informations réseau du serveur
    ⚠️ À SUPPRIMER EN PRODUCTION !
    ---
    tags:
      - Debug
    responses:
      200:
        description: Informations réseau
    """
    try:
        import os
        
        return jsonify({
            "hostname": socket.gethostname(),
            "environment_vars": {
                "PORT": os.getenv("PORT"),
                "ENVIRONMENT": os.getenv("ENVIRONMENT"),
                "DEBUG": os.getenv("DEBUG"),
                "DB_HOST": os.getenv("DB_HOST"),
                "DB_NAME": os.getenv("DB_NAME")
            }
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500