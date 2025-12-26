"""
Route d'inscription
"""

from flask import request, jsonify
from app.config.database import get_db_connection
from app.utils.auth import hash_password, create_access_token, create_refresh_token
from datetime import datetime, timedelta


def register():
    """
    Inscription d'un nouvel utilisateur
    ---
    tags:
      - Authentication
    consumes:
      - application/json
    produces:
      - application/json
    parameters:
      - name: body
        in: body
        required: true
        description: Données d'inscription
        schema:
          type: object
          required:
            - phone
            - password
            - name
            - role
          properties:
            phone:
              type: string
              example: "+237690000000"
              description: Numéro de téléphone au format international
            password:
              type: string
              example: "password123"
              description: Mot de passe (minimum 6 caractères)
            name:
              type: string
              example: "Jean Dupont"
              description: Nom complet
            role:
              type: string
              enum: [client, coiffeur, gerant]
              example: "client"
              description: Rôle de l'utilisateur
            email:
              type: string
              example: "jean@example.com"
              description: Email (optionnel)
    responses:
      201:
        description: Inscription réussie
        schema:
          type: object
          properties:
            message:
              type: string
              example: "Inscription réussie"
            access_token:
              type: string
            refresh_token:
              type: string
            user:
              type: object
      400:
        description: Données invalides
        schema:
          type: object
          properties:
            error:
              type: string
      500:
        description: Erreur serveur
    """
    try:
        data = request.get_json()
        
        # Validation des données
        phone = data.get('phone')
        password = data.get('password')
        name = data.get('name')
        role = data.get('role', 'client')
        email = data.get('email')
        
        # Vérifications
        if not phone or not password or not name:
            return jsonify({"error": "Téléphone, mot de passe et nom requis"}), 400
        
        if role not in ['client', 'coiffeur', 'gerant']:
            return jsonify({"error": "Rôle invalide. Valeurs acceptées: client, coiffeur, gerant"}), 400
        
        if len(password) < 6:
            return jsonify({"error": "Le mot de passe doit contenir au moins 6 caractères"}), 400
        
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            # Vérifier si le téléphone existe déjà
            cursor.execute("SELECT id FROM users WHERE phone = %s", (phone,))
            if cursor.fetchone():
                return jsonify({"error": "Ce numéro de téléphone est déjà enregistré"}), 400
            
            # Vérifier si l'email existe déjà (si fourni)
            if email:
                cursor.execute("SELECT id FROM users WHERE email = %s", (email,))
                if cursor.fetchone():
                    return jsonify({"error": "Cet email est déjà enregistré"}), 400
            
            # Hasher le mot de passe
            password_hash = hash_password(password)
            
            # Créer l'utilisateur
            cursor.execute(
                """
                INSERT INTO users (phone, password_hash, name, email, role, is_active, created_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """,
                (phone, password_hash, name, email, role, True, datetime.utcnow())
            )
            conn.commit()
            
            user_id = cursor.lastrowid
            
            # Générer les tokens
            access_token = create_access_token(user_id=user_id, role=role, phone=phone)
            refresh_token = create_refresh_token(user_id=user_id)
            
            # Stocker le refresh token
            expires_at = datetime.utcnow() + timedelta(days=30)
            cursor.execute(
                """
                INSERT INTO refresh_tokens (user_id, token, expires_at, created_at)
                VALUES (%s, %s, %s, %s)
                """,
                (user_id, refresh_token, expires_at, datetime.utcnow())
            )
            conn.commit()
            
            # Récupérer les données complètes de l'utilisateur
            cursor.execute(
                """
                SELECT id, phone, name, email, role, loyalty_level, 
                       loyalty_points, total_reservations, is_active, created_at
                FROM users 
                WHERE id = %s
                """,
                (user_id,)
            )
            user = cursor.fetchone()
            
            return jsonify({
                "message": "Inscription réussie",
                "access_token": access_token,
                "refresh_token": refresh_token,
                "user": user
            }), 201
        
    except Exception as e:
        return jsonify({"error": f"Erreur lors de l'inscription: {str(e)}"}), 500
