"""
Blueprint d'authentification
Regroupe toutes les routes d'authentification
"""

from flask import Blueprint
from app.utils.auth import token_required

# Importer les fonctions de routes
from .register import register
from .login import login
from .refresh import refresh
from .logout import logout
from .profile import get_profile, update_profile

# Créer le blueprint
bp = Blueprint('auth', __name__)

# ==========================================
# ROUTES PUBLIQUES (sans authentification)
# ==========================================

@bp.route('/register', methods=['POST'])
def route_register():
    """Inscription d'un nouvel utilisateur"""
    return register()
route_register.__doc__ = register.__doc__


@bp.route('/login', methods=['POST'])
def route_login():
    """Connexion d'un utilisateur"""
    return login()
route_login.__doc__ = login.__doc__


@bp.route('/refresh', methods=['POST'])
def route_refresh():
    """Rafraîchir les tokens"""
    return refresh()
route_refresh.__doc__ = refresh.__doc__


# ==========================================
# ROUTES PROTÉGÉES (authentification requise)
# ==========================================

@bp.route('/logout', methods=['POST'])
@token_required
def route_logout(current_user):
    """Déconnexion de l'utilisateur"""
    return logout(current_user)
route_logout.__doc__ = logout.__doc__


@bp.route('/me', methods=['GET'])
@token_required
def route_get_profile(current_user):
    """Récupérer le profil de l'utilisateur connecté"""
    return get_profile(current_user)
route_get_profile.__doc__ = get_profile.__doc__


@bp.route('/me', methods=['PUT'])
@token_required
def route_update_profile(current_user):
    """Mettre à jour le profil de l'utilisateur connecté"""
    return update_profile(current_user)
route_update_profile.__doc__ = update_profile.__doc__
