
from slowapi import Limiter
from slowapi.util import get_remote_address


# =====================================
# RATE LIMITER CONFIGURATION
# =====================================

limiter = Limiter(
    key_func=get_remote_address,
    storage_uri="memory://",
    headers_enabled=False
)

