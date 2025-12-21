"""
Route de debug TEMPORAIRE pour diagnostiquer la connexion DB
À SUPPRIMER EN PRODUCTION !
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
    À SUPPRIMER APRÈS RÉSOLUTION DU PROBLÈME !
    """
    try:
        # Test 1 : Résolution DNS
        try:
            ip = socket.gethostbyname(settings.DB_HOST)
            dns_status = f"✅ Résolu : {ip}"
        except socket.gaierror as e:
            ip = None
            dns_status = f"❌ Erreur DNS : {e}"
        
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
            conn.close()
            mysql_status = "✅ Connexion MySQL réussie"
        except Exception as e:
            mysql_status = f"❌ Erreur MySQL : {str(e)}"
        
        return jsonify({
            "db_config": {
                "host": settings.DB_HOST,
                "port": settings.DB_PORT,
                "database": settings.DB_NAME,
                "user": settings.DB_USER,
                # NE JAMAIS afficher le password !
            },
            "dns_resolution": {
                "hostname": settings.DB_HOST,
                "ip": ip,
                "status": dns_status
            },
            "mysql_connection": {
                "status": mysql_status
            }
        }), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@bp.route('/debug/env', methods=['GET'])
def debug_env():
    """Vérifier les variables d'environnement"""
    return jsonify({
        "environment": settings.ENVIRONMENT,
        "debug": settings.DEBUG,
        "db_host": settings.DB_HOST,
        "db_port": settings.DB_PORT,
        "db_name": settings.DB_NAME,
        "db_user": settings.DB_USER,
        "has_password": bool(settings.DB_PASSWORD)
    }), 200