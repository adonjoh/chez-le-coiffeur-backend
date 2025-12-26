"""
Route de profil utilisateur
"""

from flask import jsonify
from app.config.database import get_db_connection


def get_profile(current_user):
    """
    Récupérer le profil de l'utilisateur connecté
    ---
    tags:
      - Authentication
    security:
      - Bearer: []
    produces:
      - application/json
    responses:
      200:
        description: Profil utilisateur
        schema:
          type: object
          properties:
            user:
              type: object
              properties:
                id:
                  type: integer
                phone:
                  type: string
                name:
                  type: string
                email:
                  type: string
                role:
                  type: string
                loyalty_level:
                  type: string
                loyalty_points:
                  type: integer
                total_reservations:
                  type: integer
      401:
        description: Non authentifié
      404:
        description: Utilisateur non trouvé
      500:
        description: Erreur serveur
    """
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT id, phone, name, email, role, loyalty_level, 
                       loyalty_points, total_reservations, no_show_count,
                       is_active, is_blocked, created_at, last_login_at
                FROM users 
                WHERE id = %s
                """,
                (current_user['user_id'],)
            )
            user = cursor.fetchone()
            
            if not user:
                return jsonify({"error": "Utilisateur non trouvé"}), 404
            
            return jsonify({
                "user": user
            }), 200
        
    except Exception as e:
        return jsonify({"error": f"Erreur lors de la récupération du profil: {str(e)}"}), 500


def update_profile(current_user):
    """
    Mettre à jour le profil de l'utilisateur connecté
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
        description: Données à mettre à jour
        schema:
          type: object
          properties:
            name:
              type: string
              example: "Nouveau nom"
              description: Nouveau nom (optionnel)
            email:
              type: string
              example: "nouveau@email.com"
              description: Nouvel email (optionnel)
    responses:
      200:
        description: Profil mis à jour
        schema:
          type: object
          properties:
            message:
              type: string
            user:
              type: object
      400:
        description: Données invalides
      401:
        description: Non authentifié
      500:
        description: Erreur serveur
    """
    try:
        from flask import request
        from datetime import datetime
        
        data = request.get_json()
        
        name = data.get('name')
        email = data.get('email')
        
        # Au moins un champ doit être fourni
        if not name and not email:
            return jsonify({"error": "Au moins un champ à mettre à jour doit être fourni"}), 400
        
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            # Vérifier si l'email existe déjà (si fourni et différent)
            if email:
                cursor.execute(
                    "SELECT id FROM users WHERE email = %s AND id != %s",
                    (email, current_user['user_id'])
                )
                if cursor.fetchone():
                    return jsonify({"error": "Cet email est déjà utilisé par un autre compte"}), 400
            
            # Construire la requête de mise à jour dynamiquement
            update_fields = []
            update_values = []
            
            if name:
                update_fields.append("name = %s")
                update_values.append(name)
            
            if email:
                update_fields.append("email = %s")
                update_values.append(email)
            
            # Ajouter updated_at
            update_fields.append("updated_at = %s")
            update_values.append(datetime.utcnow())
            
            # Ajouter l'ID à la fin pour la clause WHERE
            update_values.append(current_user['user_id'])
            
            # Exécuter la mise à jour
            query = f"UPDATE users SET {', '.join(update_fields)} WHERE id = %s"
            cursor.execute(query, tuple(update_values))
            conn.commit()
            
            # Récupérer le profil mis à jour
            cursor.execute(
                """
                SELECT id, phone, name, email, role, loyalty_level, 
                       loyalty_points, total_reservations, no_show_count,
                       is_active, is_blocked, created_at, updated_at, last_login_at
                FROM users 
                WHERE id = %s
                """,
                (current_user['user_id'],)
            )
            user = cursor.fetchone()
            
            return jsonify({
                "message": "Profil mis à jour avec succès",
                "user": user
            }), 200
        
    except Exception as e:
        return jsonify({"error": f"Erreur lors de la mise à jour du profil: {str(e)}"}), 500
