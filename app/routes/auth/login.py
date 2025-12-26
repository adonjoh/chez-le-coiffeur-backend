"""
Route de connexion
"""

from flask import request, jsonify
from app.config.database import get_db_connection
from app.utils.auth import verify_password, create_access_token, create_refresh_token
from datetime import datetime, timedelta


def login():
    """
    Connexion d'un utilisateur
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
        description: Identifiants de connexion
        schema:
          type: object
          required:
            - phone
            - password
          properties:
            phone:
              type: string
              example: "+237690000000"
              description: Numéro de téléphone
            password:
              type: string
              example: "password123"
              description: Mot de passe
    responses:
      200:
        description: Connexion réussie
        schema:
          type: object
          properties:
            message:
              type: string
              example: "Connexion réussie"
            access_token:
              type: string
            refresh_token:
              type: string
            user:
              type: object
      401:
        description: Identifiants incorrects
      403:
        description: Compte bloqué ou désactivé
      500:
        description: Erreur serveur
    """
    try:
        data = request.get_json()
        
        phone = data.get('phone')
        password = data.get('password')
        
        if not phone or not password:
            return jsonify({"error": "Téléphone et mot de passe requis"}), 400
        
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            # Récupérer l'utilisateur
            cursor.execute(
                """
                SELECT id, phone, password_hash, name, email, role, 
                       loyalty_level, loyalty_points, total_reservations, 
                       is_active, is_blocked
                FROM users 
                WHERE phone = %s
                """,
                (phone,)
            )
            user = cursor.fetchone()
            
            # Utilisateur non trouvé
            if not user:
                return jsonify({"error": "Identifiants incorrects"}), 401
            
            # Vérifier le mot de passe
            if not verify_password(password, user['password_hash']):
                return jsonify({"error": "Identifiants incorrects"}), 401
            
            # Vérifier si le compte est bloqué
            if user['is_blocked']:
                return jsonify({"error": "Votre compte a été bloqué. Contactez le support."}), 403
            
            # Vérifier si le compte est actif
            if not user['is_active']:
                return jsonify({"error": "Votre compte a été désactivé"}), 403
            
            # Générer les tokens
            access_token = create_access_token(
                user_id=user['id'],
                role=user['role'],
                phone=user['phone']
            )
            refresh_token = create_refresh_token(user_id=user['id'])
            
            # Stocker le refresh token
            expires_at = datetime.utcnow() + timedelta(days=30)
            cursor.execute(
                """
                INSERT INTO refresh_tokens (user_id, token, expires_at, created_at)
                VALUES (%s, %s, %s, %s)
                """,
                (user['id'], refresh_token, expires_at, datetime.utcnow())
            )
            
            # Mettre à jour last_login_at
            cursor.execute(
                "UPDATE users SET last_login_at = %s WHERE id = %s",
                (datetime.utcnow(), user['id'])
            )
            
            # Log d'audit
            cursor.execute(
                """
                INSERT INTO audit_logs (user_id, action, entity_type, ip_address, user_agent, created_at)
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (user['id'], 'USER_LOGIN', 'user', request.remote_addr, 
                 request.user_agent.string, datetime.utcnow())
            )
            
            conn.commit()
            
            # Préparer les données utilisateur (sans le password_hash)
            user_data = {
                "id": user['id'],
                "phone": user['phone'],
                "name": user['name'],
                "email": user['email'],
                "role": user['role'],
                "loyalty_level": user['loyalty_level'],
                "loyalty_points": user['loyalty_points'],
                "total_reservations": user['total_reservations']
            }
            
            return jsonify({
                "message": "Connexion réussie",
                "access_token": access_token,
                "refresh_token": refresh_token,
                "user": user_data
            }), 200
        
    except Exception as e:
        return jsonify({"error": f"Erreur lors de la connexion: {str(e)}"}), 500
