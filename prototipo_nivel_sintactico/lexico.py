import re, ipaddress
from datetime import datetime

RE_IPV4 = re.compile(r"^(?:(?:25[0-5]|2[0-4][0-9]|1[0-9]{2}|[1-9][0-9]|[0-9])\.){3}(?:25[0-5]|2[0-4][0-9]|1[0-9]{2}|[1-9][0-9]|[0-9])$")
RE_ISO = re.compile(r"^20[0-9]{2}-(?:0[1-9]|1[0-2])-(?:0[1-9]|[12][0-9]|3[01])T(?:[01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9](?:Z|[+-](?:[01][0-9]|2[0-3]):[0-5][0-9])$")
RE_USER = re.compile(r"^[a-z_][a-z0-9_-]{2,15}$")
RE_PORT = re.compile(r"^(?:[1-9]|[1-9][0-9]{1,3}|[1-5][0-9]{4}|6[0-4][0-9]{3}|65[0-4][0-9]{2}|655[0-2][0-9]|6553[0-5])$")

def es_ip(s): return bool(RE_IPV4.fullmatch(s))
def es_puerto(s): return bool(RE_PORT.fullmatch(s))
def es_usuario(s): return bool(RE_USER.fullmatch(s))

def es_fecha(s):
    """Regex + validación real de calendario (restricción no regular 2.2.1)."""
    if not RE_ISO.fullmatch(s): return False
    try:
        datetime.fromisoformat(s.replace("Z", "+00:00"))
        return True
    except ValueError:
        return False

def clasificar_ip(s):
    """Coherencia semántica (restricción no regular 2.2.3)."""
    if not es_ip(s): return None
    ip = ipaddress.ip_address(s)
    if ip.is_loopback: return "loopback"
    if ip.is_private: return "privada"
    if ip.is_reserved or ip.is_unspecified or ip.is_multicast: return "reservada"
    return "publica"

def parsear_registro(linea):
    """Formato: <fecha> <usuario> <ip> <puerto> <F|S>"""
    campos = linea.split(" ")
    if len(campos) != 5: raise ValueError("número de campos inválido")
    f, u, ip, p, r = campos
    for ok, nombre in ((es_fecha(f),"fecha"),(es_usuario(u),"usuario"),(es_ip(ip),"ip"),(es_puerto(p),"puerto"),(r in ("F","S"),"resultado")):
        if not ok: raise ValueError(f"campo inválido: {nombre}")
    return {"fecha": f, "usuario": u, "ip": ip, "puerto": int(p), "resultado": r}
