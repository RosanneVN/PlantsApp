from slowapi import Limiter
from slowapi.util import get_remote_address

# Inicialización única del Limiter para evitar importaciones circulares
limiter = Limiter(key_func=get_remote_address)
