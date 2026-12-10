import re
from collections import defaultdict
from functools import lru_cache
from lexico import es_ip, es_puerto

MAPA = {"allow":"a","deny":"d","tcp":"t","udp":"u","and":"&","or":"+","not":"!","(":"(",")":")",";":";"}

def abstraer(texto):
    """Traduce una regla legible al alfabeto abstracto de la GLC."""
    out = []
    for tok in re.findall(r"\(|\)|;|[^\s();]+", texto):
        if tok in MAPA: out.append(MAPA[tok])
        elif es_ip(tok): out.append("i")
        elif es_puerto(tok): out.append("p")
        else: out.append("?")
    return "".join(out)

# ---- Parser descendente recursivo (gramática LL(1) equivalente) ----
class ErrorSintactico(Exception): pass

class Parser:
    def __init__(self, w): self.w, self.i = w, 0
    def mira(self): return self.w[self.i] if self.i < len(self.w) else "$"
    def come(self, esperados):
        c = self.mira()
        if c not in esperados: raise ErrorSintactico(f"pos {self.i}: se esperaba {sorted(esperados)} y llegó '{c}'")
        self.i += 1; return c
    def S(self):
        hijos = [self.R()]
        if self.mira() == ";":
            self.come(";"); hijos += [";", self.S()]
        return ("S", hijos)
    def R(self):
        return ("R", [("A",[self.come("ad")]), ("P",[self.come("tu")]), self.E()])
    def E(self):
        hijos = [self.T()]
        while self.mira() == "+": self.come("+"); hijos += ["+", self.T()]
        return ("E", hijos)
    def T(self):
        hijos = [self.F()]
        while self.mira() == "&": self.come("&"); hijos += ["&", self.F()]
        return ("T", hijos)
    def F(self):
        c = self.mira()
        if c == "!": self.come("!"); return ("F", ["!", self.F()])
        if c == "(":
            self.come("("); e = self.E(); self.come(")"); return ("F", ["(", e, ")"])
        return ("F", [self.come("ip")])

def analizar(w):
    p = Parser(w); arbol = p.S()
    if p.i != len(w): raise ErrorSintactico(f"pos {p.i}: símbolos sobrantes '{w[p.i:]}'")
    return arbol

def valida(w):
    try: analizar(w); return True
    except ErrorSintactico: return False

# ---- Conteo de árboles de derivación (análisis de ambigüedad) ----
G_AMB = {"E":[["E","+","E"],["E","&","E"],["!","E"],["(","E",")"],["i"],["p"]]}
G_FIN = {"E":[["E","+","T"],["T"]],"T":[["T","&","F"],["F"]],"F":[["!","F"],["(","E",")"],["i"],["p"]]}

def contar_arboles(G, w, inicio="E"):
    @lru_cache(None)
    def cnt(X, i, j):
        if X not in G: return 1 if (j-i==1 and w[i]==X) else 0
        return sum(ways(tuple(b), i, j) for b in G[X])
    @lru_cache(None)
    def ways(b, i, j):
        if not b: return 1 if i == j else 0
        if len(b) == 1: return cnt(b[0], i, j) if j > i else 0
        t = 0
        for k in range(i+1, j):
            r = ways(b[1:], k, j)
            if r: t += cnt(b[0], i, k) * r
        return t
    return cnt(inicio, 0, len(w))

def dibujar(n, pref="", ultimo=True, raiz=True):
    if isinstance(n, str): return [pref + ("└─ " if ultimo else "├─ ") + n]
    l = [n[0]] if raiz else [pref + ("└─ " if ultimo else "├─ ") + n[0]]
    hp = "" if raiz else pref + ("   " if ultimo else "│  ")
    for k, h in enumerate(n[1]): l += dibujar(h, hp, k == len(n[1])-1, False)
    return l
