from itertools import product
AFD = {"q0":{"F":"q1","S":"qA"},"q1":{"F":"q2","S":"qC"},"q2":{"F":"qB","S":"qA"},
       "qA":{"F":"q1","S":"qC"},"qC":{"F":"q1","S":"qA"},"qB":{"F":"qB","S":"qB"}}
FIN = {"qA","qC","qB"}
MIN = {"q0":{"F":"q1","S":"qExito"},"q1":{"F":"q2","S":"qExito"},"q2":{"F":"qBloqueo","S":"qExito"},
       "qExito":{"F":"q1","S":"qExito"},"qBloqueo":{"F":"qBloqueo","S":"qBloqueo"}}
FIN_MIN = {"qExito","qBloqueo"}

def correr(tabla, cadena, ini="q0"):
    e = ini
    for c in cadena: e = tabla[e][c]
    return e

def equivalentes(maxlen=8):
    n = 0
    for L in range(maxlen+1):
        for t in product("FS", repeat=L):
            w = "".join(t)
            a = correr(AFD, w); b = correr(MIN, w)
            if (a in FIN) != (b in FIN_MIN) or (a=="qB") != (b=="qBloqueo"): return False, w
            n += 1
    return True, n

class Monitor:
    """Un AFD mínimo por dirección IP."""
    def __init__(self): self.estado = {}
    def evento(self, ip, r):
        e = self.estado.get(ip, "q0")
        self.estado[ip] = MIN[e][r]
        return self.estado[ip]
