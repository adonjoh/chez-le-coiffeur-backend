from flask import Blueprint
from .phone import check_phone

bp = Blueprint('check', __name__, url_prefix='/api/v1/check')

@bp.route('/check-phone', methods=['POST'])
def route_check_phone():
    """Vérifier la disponibilité d'un numéro de téléphone"""
    return check_phone()

# Propagation de la docstring pour Swagger
route_check_phone.__doc__ = check_phone.__doc__
