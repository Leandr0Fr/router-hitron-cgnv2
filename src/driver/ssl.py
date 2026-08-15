"""Driver SSL para el router Hitron CGNV2."""

import ssl
import httpx

def get_ssl_router() -> ssl.SSLContext:
    """
    El firmware solo habla TLS 1.0 + AES256-SHA + renegociación legacy.
    """
    ctx = httpx.create_ssl_context(verify=False)
    ctx.minimum_version = ssl.TLSVersion.TLSv1
    ctx.set_ciphers("DEFAULT:@SECLEVEL=0")
    ctx.options |= ssl.OP_LEGACY_SERVER_CONNECT
    return ctx
