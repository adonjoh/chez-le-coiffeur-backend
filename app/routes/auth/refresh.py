"""
Route de rafraîchissement des tokens
"""

from flask import request, jsonify
from app.config.database import get_db_connection
from app.utils.auth import create_access_token, create_refresh_token
from datetime import datetime, timedelta


def refresh():
    """
    Rafraîchir les tokens d'authentification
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
        description: Refresh token
        schema:
          type: object
          required:
            - refresh_token
          properties:
            refresh_token:
              type: string
              example: "votre_refresh_token_ici"
              description: Refresh token reçu lors de la connexion
    responses:
      200:
        description: Tokens rafraîchis
        schema:
          type: object
          properties:
            message:
              type: string
            access_token:
              type: string
            refresh_token:
              type: string
      401:
        description: Token invalide ou expiré
      500:
        description: Erreur serveur
    """
    try:
        data = request.get_json()
        old_refresh_token = data.get('refresh_token')
        
        if not old_refresh_token:
            return jsonify({"error": "Refresh token requis"}), 400
        
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            # Vérifier le refresh token
            cursor.execute(
                """
                SELECT user_id, expires_at, is_revoked
                FROM refresh_tokens
                WHERE token = %s
                """,
                (old_refresh_token,)
            )
            token_data = cursor.fetchone()
            
            # Token non trouvé
            if not token_data:
                return jsonify({"error": "Token invalide"}), 401
            
            # Token révoqué
            if token_data['is_revoked']:
                return jsonify({"error": "Token révoqué"}), 401
            
            # Token expiré
            if datetime.utcnow() > token_data['expires_at']:
                # Révoquer le token expiré
                cursor.execute(
                    "UPDATE refresh_tokens SET is_revoked = 1 WHERE token = %s",
                    (old_refresh_token,)
                )
                conn.commit()
                return jsonify({"error": "Token expiré. Veuillez vous reconnecter"}), 401
            
            # Récupérer les infos utilisateur
            user_id = token_data['user_id']
            cursor.execute(
                "SELECT phone, role, is_active, is_blocked FROM users WHERE id = %s",
                (user_id,)
            )
            user = cursor.fetchone()
            
            # Vérifier que l'utilisateur existe toujours
            if not user:
                return jsonify({"error": "Utilisateur non trouvé"}), 401
            
            # Vérifier que le compte est toujours actif
            if not user['is_active'] or user['is_blocked']:
                return jsonify({"error": "Compte désactivé ou bloqué"}), 403
            
            # Générer de nouveaux tokens
            new_access_token = create_access_token(
                user_id=user_id,
                role=user['role'],
                phone=user['phone']
            )
            new_refresh_token = create_refresh_token(user_id=user_id)
            
            # Révoquer l'ancien refresh token
            cursor.execute(
                "UPDATE refresh_tokens SET is_revoked = 1 WHERE token = %s",
                (old_refresh_token,)
            )
            
            # Stocker le nouveau refresh token
            expires_at = datetime.utcnow() + timedelta(days=30)
            cursor.execute(
                """
                INSERT INTO refresh_tokens (user_id, token, expires_at, created_at)
                VALUES (%s, %s, %s, %s)
                """,
                (user_id, new_refresh_token, expires_at, datetime.utcnow())
            )
            
            conn.commit()
            
            return jsonify({
                "message": "Tokens rafraîchis avec succès",
                "access_token": new_access_token,
                "refresh_token": new_refresh_token
            }), 200
        
    except Exception as e:
        return jsonify({"error": f"Erreur lors du rafraîchissement: {str(e)}"}), 500
