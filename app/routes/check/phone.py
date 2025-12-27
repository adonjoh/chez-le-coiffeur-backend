import pymysql
from flask import jsonify, request
from app.config.database import get_db_connection

def check_phone():
    """
    Vérifie si un numéro de téléphone existe déjà dans la base de données
    ---
    tags:
      - Check
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          properties:
            phone:
              type: string
              example: "+2250701020304"
              description: Le numéro de téléphone à vérifier
    responses:
      200:
        description: Résultat de la vérification
        schema:
          type: object
          properties:
            available:
              type: boolean
              description: True si le numéro est libre, False s'il est déjà utilisé
            message:
              type: string
              example: "Ce numéro est disponible"
      400:
        description: Erreur dans la requête (numéro manquant)
      500:
        description: Erreur serveur
    """
    data = request.get_json()
    
    if not data or 'phone' not in data:
        return jsonify({"error": "Le champ 'phone' est requis"}), 400
        
    phone = data.get('phone')
    
    try:
        with get_db_connection() as connection:
            with connection.cursor(pymysql.cursors.DictCursor) as cursor:
                # Rechercher si le numéro existe déjà
                sql = "SELECT id FROM users WHERE phone = %s"
                cursor.execute(sql, (phone,))
                user = cursor.fetchone()
                
                if user:
                    return jsonify({
                        "available": False,
                        "message": "Ce numéro de téléphone est déjà utilisé"
                    }), 200
                else:
                    return jsonify({
                        "available": True,
                        "message": "Ce numéro est disponible"
                    }), 200
                    
    except Exception as e:
        return jsonify({"error": f"Erreur lors de la vérification : {str(e)}"}), 500
