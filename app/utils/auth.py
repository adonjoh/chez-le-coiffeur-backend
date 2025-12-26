"""
Utilitaires d'authentification
Gestion du hachage de mots de passe et des tokens JWT
"""

import jwt
import bcrypt
from datetime import datetime, timedelta
from functools import wraps
from flask import request, jsonify
from app.config.settings import settings


# ==========================================
# HACHAGE DE MOTS DE PASSE
# ==========================================

def hash_password(password: str) -> str:
    """
    Hasher un mot de passe avec bcrypt
    
    Args:
        password: Mot de passe en clair
    
    Returns:
        Hash du mot de passe (str)
    """
    salt = bcrypt.gensalt()
    password_hash = bcrypt.hashpw(password.encode('utf-8'), salt)
    return password_hash.decode('utf-8')


def verify_password(password: str, password_hash: str) -> bool:
    """
    Vérifier un mot de passe contre son hash
    
    Args:
        password: Mot de passe en clair à vérifier
        password_hash: Hash stocké en base de données
    
    Returns:
        True si le mot de passe correspond, False sinon
    """
    return bcrypt.checkpw(
        password.encode('utf-8'),
        password_hash.encode('utf-8')
    )


# ==========================================
# GESTION DES TOKENS JWT
# ==========================================

def create_access_token(user_id: int, role: str, phone: str) -> str:
    """
    Créer un access token JWT
    
    Args:
        user_id: ID de l'utilisateur
        role: Rôle de l'utilisateur (client, coiffeur, gerant)
        phone: Numéro de téléphone
    
    Returns:
        Token JWT encodé (str)
    """
    payload = {
        'user_id': user_id,
        'role': role,
        'phone': phone,
        'exp': datetime.utcnow() + timedelta(minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES),
        'iat': datetime.utcnow(),
        'type': 'access'
    }
    
    token = jwt.encode(
        payload,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM
    )
    
    return token


def create_refresh_token(user_id: int) -> str:
    """
    Créer un refresh token JWT
    
    Args:
        user_id: ID de l'utilisateur
    
    Returns:
        Refresh token JWT encodé (str)
    """
    payload = {
        'user_id': user_id,
        'exp': datetime.utcnow() + timedelta(days=30),
        'iat': datetime.utcnow(),
        'type': 'refresh'
    }
    
    token = jwt.encode(
        payload,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM
    )
    
    return token


def decode_access_token(token: str) -> dict:
    """
    Décoder et valider un access token JWT
    
    Args:
        token: Token JWT à décoder
    
    Returns:
        Payload du token (dict) si valide
    
    Raises:
        jwt.ExpiredSignatureError: Token expiré
        jwt.InvalidTokenError: Token invalide
    """
    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM]
        )
        
        # Vérifier que c'est bien un access token
        if payload.get('type') != 'access':
            raise jwt.InvalidTokenError("Type de token invalide")
        
        return payload
    
    except jwt.ExpiredSignatureError:
        raise jwt.ExpiredSignatureError("Token expiré")
    except jwt.InvalidTokenError as e:
        raise jwt.InvalidTokenError(f"Token invalide: {str(e)}")


# ==========================================
# DÉCORATEUR DE PROTECTION DES ROUTES
# ==========================================

def token_required(f):
    """
    Décorateur pour protéger les routes nécessitant une authentification
    
    Usage:
        @bp.route('/protected')
        @token_required
        def protected_route(current_user):
            # current_user contient les données du token décodé
            return jsonify({"user_id": current_user['user_id']})
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        
        # Récupérer le token du header Authorization
        auth_header = request.headers.get('Authorization')
        
        if auth_header:
            try:
                # Format: "Bearer <token>"
                token = auth_header.split(' ')[1]
            except IndexError:
                return jsonify({"error": "Format du token invalide. Utilisez: Bearer <token>"}), 401
        
        if not token:
            return jsonify({"error": "Token manquant. Authentification requise"}), 401
        
        try:
            # Décoder et valider le token
            current_user = decode_access_token(token)
            
            # Passer les données de l'utilisateur à la fonction protégée
            return f(current_user, *args, **kwargs)
        
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "Token expiré. Veuillez vous reconnecter"}), 401
        
        except jwt.InvalidTokenError as e:
            return jsonify({"error": f"Token invalide: {str(e)}"}), 401
        
        except Exception as e:
            return jsonify({"error": f"Erreur d'authentification: {str(e)}"}), 500
    
    return decorated


# ==========================================
# DÉCORATEUR DE VÉRIFICATION DE RÔLE
# ==========================================

def role_required(*allowed_roles):
    """
    Décorateur pour restreindre l'accès aux routes selon le rôle
    
    Usage:
        @bp.route('/admin')
        @token_required
        @role_required('gerant', 'admin')
        def admin_route(current_user):
            return jsonify({"message": "Accès autorisé"})
    
    Args:
        *allowed_roles: Rôles autorisés (client, coiffeur, gerant)
    """
    def decorator(f):
        @wraps(f)
        def decorated(current_user, *args, **kwargs):
            user_role = current_user.get('role')
            
            if user_role not in allowed_roles:
                return jsonify({
                    "error": f"Accès refusé. Rôles autorisés: {', '.join(allowed_roles)}"
                }), 403
            
            return f(current_user, *args, **kwargs)
        
        return decorated
    return decorator