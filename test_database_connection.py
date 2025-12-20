"""
Script de test de connexion à la base de données
Exécutez : python test_database_connection.py
"""

from app.config.database import get_db_connection

def test_connection():
    """Tester la connexion et lister les tables"""
    print("=" * 60)
    print("🧪 TEST DE CONNEXION À LA BASE DE DONNÉES")
    print("=" * 60)
    
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            # Test 1 : Version MySQL
            print("\n1️⃣ Test de la version MySQL...")
            cursor.execute("SELECT VERSION()")
            version = cursor.fetchone()
            print(f"   ✅ Version MySQL : {version['VERSION()']}")
            
            # Test 2 : Liste des tables
            print("\n2️⃣ Liste des tables dans la base...")
            cursor.execute("SHOW TABLES")
            tables = cursor.fetchall()
            print(f"   ✅ Nombre de tables : {len(tables)}")
            for table in tables:
                table_name = list(table.values())[0]
                print(f"      - {table_name}")
            
            # Test 3 : Compter les utilisateurs
            print("\n3️⃣ Test de requête SELECT...")
            cursor.execute("SELECT COUNT(*) as count FROM users")
            result = cursor.fetchone()
            print(f"   ✅ Nombre d'utilisateurs : {result['count']}")
            
            # Test 4 : Compter les salons
            cursor.execute("SELECT COUNT(*) as count FROM salons")
            result = cursor.fetchone()
            print(f"   ✅ Nombre de salons : {result['count']}")
            
            print("\n" + "=" * 60)
            print("🎉 TOUS LES TESTS SONT PASSÉS !")
            print("=" * 60)
            print("\n✅ La connexion à la base de données fonctionne parfaitement.")
            print("✅ Vous pouvez maintenant lancer le serveur Flask.\n")
            
            return True
            
    except Exception as e:
        print("\n" + "=" * 60)
        print("❌ ERREUR DE CONNEXION")
        print("=" * 60)
        print(f"\nErreur : {e}\n")
        print("💡 Vérifiez :")
        print("   1. Que votre fichier .env est correctement configuré")
        print("   2. Que les identifiants MySQL sont corrects")
        print("   3. Que vous avez accès à votre base de données Hostinger\n")
        return False

if __name__ == "__main__":
    test_connection()