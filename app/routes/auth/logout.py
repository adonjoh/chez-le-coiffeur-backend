"""
Route de déconnexion
"""

from flask import request, jsonify
from app.config.database import get_db_connection
from datetime import datetime


def logout(current_user):
    """
    Déconnexion de l'utilisateur
    ---
    tags:
      - Authentication
    security:
      - Bearer: []
    consumes:
      - application/json
    produces:
      - application/json
    parameters:
      - name: body
        in: body
        required: true
        description: Refresh token à révoquer
        schema:
          type: object
          required:
            - refresh_token
          properties:
            refresh_token:
              type: string
              example: "votre_refresh_token_ici"
              description: Refresh token à révoquer
    responses:
      200:
        description: Déconnexion réussie
        schema:
          type: object
          properties:
            message:
              type: string
              example: "Déconnexion réussie"
      401:
        description: Non authentifié
      500:
        description: Erreur serveur
    """
    try:
        data = request.get_json()
        refresh_token = data.get('refresh_token')
        
        if not refresh_token:
            return jsonify({"error": "Refresh token requis"}), 400
        
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            # Révoquer le refresh token
            cursor.execute(
                """
                UPDATE refresh_tokens 
                SET is_revoked = 1 
                WHERE token = %s AND user_id = %s
                """,
                (refresh_token, current_user['user_id'])
            )
            
            # Log d'audit
            cursor.execute(
                """
                INSERT INTO audit_logs (user_id, action, entity_type, ip_address, user_agent, created_at)
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (current_user['user_id'], 'USER_LOGOUT', 'user', 
                 request.remote_addr, request.user_agent.string, datetime.utcnow())
            )
            
            conn.commit()
            
            return jsonify({
                "message": "Déconnexion réussie"
            }), 200
        
    except Exception as e:
        return jsonify({"error": f"Erreur lors de la déconnexion: {str(e)}"}), 500
