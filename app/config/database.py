import pymysql
from typing import Optional
from contextlib import contextmanager
from app.config.settings import settings

class Database:
    """Gestionnaire de connexion MySQL"""
    
    def __init__(self):
        self.connection: Optional[pymysql.connections.Connection] = None
    
    def connect(self):
        """Établir une connexion à la base de données"""
        try:
            self.connection = pymysql.connect(
                host=settings.DB_HOST,
                port=settings.DB_PORT,
                user=settings.DB_USER,
                password=settings.DB_PASSWORD,
                database=settings.DB_NAME,
                charset='utf8mb4',
                cursorclass=pymysql.cursors.DictCursor,
                autocommit=False
            )
            print(f"✅ Connexion réussie à la base de données: {settings.DB_NAME}")
            return self.connection
        except Exception as e:
            print(f"❌ Erreur de connexion à la base de données: {e}")
            raise
    
    def disconnect(self):
        """Fermer la connexion à la base de données"""
        if self.connection:
            self.connection.close()
            print("🔌 Connexion à la base de données fermée")
    
    def get_connection(self):
        """Obtenir la connexion actuelle ou en créer une nouvelle"""
        if not self.connection or not self.connection.open:
            self.connect()
        return self.connection

# Instance globale de la base de données
db = Database()

@contextmanager
def get_db_connection():
    """
    Context manager pour gérer les connexions de base de données
    
    Usage:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users")
            results = cursor.fetchall()
    """
    connection = db.get_connection()
    try:
        yield connection
        connection.commit()
    except Exception as e:
        connection.rollback()
        raise e
    finally:
        pass  # On ne ferme pas la connexion ici pour la réutiliser

def init_database():
    """Initialiser la connexion à la base de données au démarrage de l'app"""
    try:
        db.connect()
        return True
    except Exception as e:
        print(f"Échec de l'initialisation de la base de données: {e}")
        return False

def close_database():
    """Fermer la connexion à la base de données à l'arrêt de l'app"""
    db.disconnect()