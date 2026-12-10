import unittest
from lexico import *
from automata import *
from sintactico import *

class Lex(unittest.TestCase):
    def test_ip(self):
        for s in ["0.0.0.0","255.255.255.255","192.168.1.1","203.0.113.99"]: self.assertTrue(es_ip(s), s)
        for s in ["","256.100.50.25","192.168.01.1","192.168.1","192.168.1.1.1","192.168. 1.1","192.168.-1.5"]: self.assertFalse(es_ip(s), s)
    def test_fecha(self):
        for s in ["2026-01-01T00:00:00Z","2026-06-15T08:45:12-05:00","2024-02-29T10:00:00Z"]: self.assertTrue(es_fecha(s), s)
        for s in ["","2026-13-01T10:00:00Z","2026-05-10T24:00:00Z","2026-05-10T12:00:00","2026-02-30T10:00:00Z","2026-02-29T10:00:00Z"]: self.assertFalse(es_fecha(s), s)
    def test_usuario_puerto(self):
        for s in ["usr","_system","dev-ops01"]: self.assertTrue(es_usuario(s))
        for s in ["","ab","1admin","Admin","user@host","usuario_demasiado_largo"]: self.assertFalse(es_usuario(s))
        for s in ["1","22","65535"]: self.assertTrue(es_puerto(s))
        for s in ["","0","65536","080","-22","80.5"]: self.assertFalse(es_puerto(s))
    def test_clasificar(self):
        self.assertEqual(clasificar_ip("127.0.0.1"),"loopback"); self.assertEqual(clasificar_ip("192.168.1.1"),"privada")
        self.assertEqual(clasificar_ip("203.0.113.99"),"publica" if not __import__("ipaddress").ip_address("203.0.113.99").is_private else "privada")
    def test_registro(self):
        r = parsear_registro("2026-12-09T14:30:05Z root 203.0.113.99 22 F"); self.assertEqual(r["resultado"],"F")
        with self.assertRaises(ValueError): parsear_registro("2026-12-09T14:30:05Z Root 203.0.113.99 22 F")

class Aut(unittest.TestCase):
    def test_tabla(self):
        esp = {"":("q0",False),"S":("qExito",True),"F":("q1",False),"FF":("q2",False),"FFF":("qBloqueo",True),
               "FS":("qExito",True),"FFS":("qExito",True),"SFF":("q2",False),"SFFF":("qBloqueo",True),"FFFS":("qBloqueo",True)}
        for w,(e,a) in esp.items():
            s = correr(MIN, w); self.assertEqual((s, s in FIN_MIN), (e,a), w)
    def test_equivalencia(self):
        ok, n = equivalentes(8); self.assertTrue(ok); self.assertEqual(n, 511)
    def test_monitor(self):
        m = Monitor()
        for r in "FF": m.evento("1.1.1.1", r)
        self.assertEqual(m.evento("2.2.2.2","F"), "q1")
        self.assertEqual(m.evento("1.1.1.1","F"), "qBloqueo")

class Sint(unittest.TestCase):
    def test_validas(self):
        for w in ["dti","dt(i&p)","au!p","dti;au!p","dti+p&i","at!(i+p)&!!p","dt((i))"]: self.assertTrue(valida(w), w)
    def test_invalidas(self):
        for w in ["","dt","dt(i&p","dti&","t(i)","dti;","dti)","dt()","xti","dtii","dti;;au p","dt!","(i)"]: self.assertFalse(valida(w), w)
    def test_abstraer(self):
        self.assertEqual(abstraer("deny tcp (203.0.113.99 and 22)"), "dt(i&p)")
        self.assertTrue(valida(abstraer("allow udp not 10.0.0.1 ; deny tcp 8.8.8.8 or 443")))
        self.assertFalse(valida(abstraer("deny tcp 999.1.1.1")))
    def test_ambiguedad(self):
        self.assertEqual(contar_arboles(G_AMB,"i+p&i"), 2)
        self.assertEqual(contar_arboles(G_AMB,"i+p+i"), 2)
        for w in ["i+p&i","i+p+i","i&p&i+p","!i&p+(i+p)&i","i+i+i+i+i"]:
            self.assertEqual(contar_arboles(G_FIN,w), 1, w)
        self.assertGreater(contar_arboles(G_AMB,"i+i+i+i+i"), 2)

if __name__ == "__main__": unittest.main(verbosity=2)
