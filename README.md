# Evaluación Sumativa U2 - Teoría de Autómatas y Computabilidad Avanzada

Análisis de registros de autenticación SSH para detección de ataques de fuerza bruta mediante tres niveles formales: léxico (expresiones regulares), estados (autómatas finitos deterministas) y sintáctico (gramática libre de contexto).

**Universidad:** Universidad Nacional de Loja  
**Facultad:** Facultad de la Energía, las Industrias y los Recursos No Renovables  
**Materia:** Teoría de Autómatas y Computabilidad Avanzada  
**Ciclo:** Sexto "A"  
**Docente:** Ing. Genoveva Suing  
**Fecha:** 09 de Diciembre de 2026  
**Repositorio:** https://github.com/IsraelSRodriguezT/Evaluacion_Sumativa_U2_Automatas.git

## Integrantes y roles

| Integrante | Rol principal | Aportes concretos | % Participación |
|------------|---------------|-------------------|-----------------|
| Israel Rodríguez | Coordinación | Planificación, integración del informe y del repositorio, control de avances | 20% |
| Isaac Cartuche | Nivel léxico | Expresiones regulares, conjuntos de prueba y validador de datos | 20% |
| Leonardo Sánchez | Autómatas | Construcción, conversión, minimización y verificación en JFLAP | 20% |
| Carlos Granda | Gramática | Diseño de la GLC, derivaciones y árboles de derivación | 20% |
| Tayron Morales | Implementación y pruebas | Integración del prototipo, pruebas automáticas y demostración | 20% |

## Estructura del proyecto

```
Evaluacion_Sumativa_U2_Automatas/
├── automatas/
│   ├── Fecha_ISO8601_AFN.jff              # AFN 86 estados - ISO 8601
│   ├── Fecha_ISO8601_AFD.jff              # AFD 37 estados - ISO 8601
│   ├── Fecha_ISO8601_AFD_minimo.jff       # AFD mínimo 31 estados - ISO 8601
│   ├── Puerto_Red_AFN.jff                 # AFN 74 estados - Puerto
│   ├── Puerto_Red_AFD.jff                 # AFD 24 estados - Puerto
│   ├── Puerto_Red_AFD_minimo.jff          # AFD mínimo 11 estados - Puerto
│   └── Proceso_Fuerza_Bruta_AFD.jff       # AFD 4 estados - Fuerza bruta
├── Gramatica Libre de contexto/
│   └── gramatica.jff                      # GLC en formato JFLAP
├── prototipo_nivel_sintactico/
│   ├── lexico.py                          # Validadores léxicos (regex + datetime + ipaddress)
│   ├── automata.py                        # AFD fuerza bruta, equivalencia, Monitor por IP
│   ├── sintactico.py                      # abstraer(), Parser LL(1), análisis ambigüedad
│   └── test_proto.py                      # Suite de pruebas unittest (31 tests)
└── README.md                              # Este archivo
```

## Requisitos e instalación

- **Python 3.8+**
- Solo biblioteca estándar: `re`, `datetime`, `ipaddress`, `itertools`, `functools`, `unittest`
- Sin dependencias externas (no requiere `pip install`)

```bash
git clone https://github.com/IsraelSRodriguezT/Evaluacion_Sumativa_U2_Automatas.git
cd Evaluacion_Sumativa_U2_Automatas/prototipo_nivel_sintactico
```

## Ejecución de pruebas

```bash
python -m unittest test_proto -v
```

Ejecuta aproximadamente 31 pruebas cubriendo:

- **Nivel léxico (12 tests):** validadores IPv4, ISO 8601, usuario, puerto, clasificación IP, parseo de registros
- **Nivel de estados (7 tests):** tabla de transiciones, equivalencia AFD/AFD-mínimo (511 secuencias), Monitor por IP
- **Nivel sintáctico (12 tests):** reglas válidas/inválidas, función abstraer, análisis de ambigüedad (G_amb vs G)

## Uso del prototipo

```python
from lexico import es_ip, es_fecha, es_usuario, es_puerto, clasificar_ip, parsear_registro
from automata import correr, Monitor, equivalentes
from sintactico import abstraer, valida, analizar, contar_arboles, G_FIN, G_AMB
```

### Módulo léxico (`lexico.py`)

| Función | Descripción |
|---------|-------------|
| `es_ip(s)` | Valida IPv4 (0.0.0.0 - 255.255.255.255, sin ceros iniciales) |
| `es_fecha(s)` | Valida ISO 8601 + calendario real (datetime) |
| `es_usuario(s)` | Valida POSIX: [a-z_][a-z0-9_-]{2,15} |
| `es_puerto(s)` | Valida 1-65535 sin ceros iniciales |
| `clasificar_ip(s)` | Retorna: loopback, privada, reservada, publica (ipaddress) |
| `parsear_registro(linea)` | Parsea `<fecha> <usuario> <ip> <puerto> <F\|S>`, lanza ValueError si inválido |

### Módulo de autómatas (`automata.py`)

| Elemento | Descripción |
|----------|-------------|
| `AFD` / `FIN` | AFD original 6 estados para fuerza bruta |
| `MIN` / `FIN_MIN` | AFD minimizado 5 estados (q0, q1, q2, qExito, qBloqueo) |
| `correr(tabla, cadena)` | Simula AFD, retorna estado final |
| `equivalentes(maxlen=8)` | Verifica equivalencia exhaustiva (511 secuencias F/S) |
| `Monitor` | Clase que mantiene un AFD mínimo por dirección IP; `evento(ip, 'F'\|'S')` retorna estado actual |

### Módulo sintáctico (`sintactico.py`)

| Función | Descripción |
|---------|-------------|
| `abstraer(texto)` | Traduce regla legible a alfabeto GLC: IP→`i`, puerto→`p`, operadores→`+ & ! ( ) ;`, otro→`?` |
| `valida(cadena)` | True/False según gramática G |
| `analizar(cadena)` | Retorna árbol de derivación (tuplas anidadas) o lanza `ErrorSintactico` |
| `contar_arboles(G, w)` | Cuenta árboles de derivación (CYK memoizado) para análisis de ambigüedad |
| `dibujar(arbol)` | Retorna lista de líneas para impresión visual del árbol |

**Gramática G (desambiguada):**
```
E → E + T | T
T → T & F | F
F → ! F | ( E ) | i | p
```
Precedencia: `!` > `&` > `+` ; Asociatividad: izquierda ; `;` separa reglas múltiples

**Gramática G_amb (ambigua de referencia):**
```
E → E + E | E & E | ! E | ( E ) | i | p
```

## Archivos JFLAP

Los archivos `.jff` en `automatas/` y `Gramatica Libre de contexto/` se cargan directamente en JFLAP.

**Verificación con Multiple Run:**
1. Abrir `.jff` en JFLAP
2. Menu: Input → Multiple Run → Load Inputs
3. Usar archivos de `casos_jflap/` (entradas F/S para autómatas, cadenas i/p/+/&/!/()/; para GLC)
4. Comparar resultados con tablas del informe (Tabla 6: 11/11 coincidencias)

**Modelos disponibles:**
- ISO 8601: AFN 86 est → AFD 37 est → AFD-mín 31 est
- Puerto: AFN 74 est → AFD 24 est → AFD-mín 11 est
- Fuerza bruta: AFD 4 estados (q0→q1→q2→q3 bloqueo)
- GLC: gramatica.jff

## Niveles formales implementados

### 1. Nivel léxico
Cuatro expresiones regulares con validaciones complementarias para restricciones no regulares:
- **IPv4:** `^(?:(?:25[0-5]|2[0-4][0-9]|1[0-9]{2}|[1-9][0-9]|[0-9])\.){3}(?:25[0-5]|2[0-4][0-9]|1[0-9]{2}|[1-9][0-9]|[0-9])$`
- **ISO 8601:** `^20[0-9]{2}-(?:0[1-9]|1[0-2])-(?:0[1-9]|[12][0-9]|3[01])T(?:[01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9](?:Z|[+-](?:[01][0-9]|2[0-3]):[0-5][0-9])$` + `datetime.fromisoformat` para validez real de calendario
- **Usuario:** `^[a-z_][a-z0-9_-]{2,15}$` (estándar POSIX/Linux auth.log)
- **Puerto:** `^(?:[1-9]|[1-9][0-9]{1,3}|[1-5][0-9]{4}|6[0-4][0-9]{3}|65[0-4][0-9]{2}|655[0-2][0-9]|6553[0-5])$`

**Restricciones no regulares resueltas:**
- 2.2.1 Validez días/mes/año bisiesto → `datetime`
- 2.2.2 Detección fuerza bruta → AFD + contadores por IP
- 2.2.3 Coherencia semántica IP → `ipaddress` (loopback, privada, reservada, pública)
- 2.2.4 Estructuras anidadas firewall → GLC + parser

### 2. Nivel de estados
AFD diseñado directamente para detección de fuerza bruta:
- **Estados:** q0 (inicial), q1 (1 fallo), q2 (2 fallos), q3/bloqueo (3 fallos)
- **Alfabeto:** {F (fallo), S (éxito)}
- **Criterio:** 3 fallos consecutivos → bloqueo absorbente; éxito reinicia conteo
- **Minimización:** 6 → 5 estados (qExito fusiona q0/qA/qC; qBloqueo absorbente)
- **Equivalencia verificada:** 511 secuencias longitud 0-8

### 3. Nivel sintáctico
GLC para validar reglas de firewall encadenadas:
- **Alfabeto abstracto:** `{i, p, +, &, !, (, ), ;}`
- **Precedencia:** `!` (unario) > `&` (AND) > `+` (OR)
- **Asociatividad:** izquierda en `+` y `&`
- **Agrupación:** paréntesis balanceados obligatorios
- **Múltiples reglas:** separadas por `;`
- **Desambiguación:** estratificación en E/T/F + recursión izquierda exclusiva
- **Análisis ambigüedad:** G_amb genera 2 árboles para `i+p&i`, 14 para `i+i+i+i+i`; G genera 1 siempre

## Resultados de verificación

| Métrica | Resultado |
|---------|-----------|
| Pruebas automáticas ejecutadas / aprobadas | 31 / 31 |
| Secuencias F/S comparadas (AFD vs AFD-mín) | 511 / 511 |
| Reglas de firewall inválidas rechazadas | 12 / 12 |
| Árboles `i+p&i` en G_amb / en G | 2 / 1 |
| Árboles `i+i+i+i+i` en G_amb / en G | 14 / 1 |
| Coincidencia motor vs JFLAP (fuerza bruta) | 11 / 11 |

## Bibliografía

[1] Khandait, P. Tiwari, N. Hubballi, "Who is Trying to Compromise Your SSH Server? An Analysis of Authentication Logs and Detection of Bruteforce Attacks," in *Adjunct Proceedings of the 2021 International Conference on Distributed Computing and Networking (ICDCN '21)*, Nara, Japan, 2021, pp. 127–132, doi: 10.1145/3427477.3429772.

[2] M. H. M. Bhuiyan, B. Çakar, E. H. Burmane, J. C. Davis, and C.-A. Staicu, "SoK: A Literature and Engineering Review of Regular Expression Denial of Service (ReDoS)," in *Proceedings of the 20th ACM Asia Conference on Computer and Communications Security (ASIA CCS '25)*, Hanoi, Vietnam, 2025, pp. 1659–1675, doi: 10.1145/3708821.3733912.

[3] Baeldung, "A Guide to POSIX," www.baeldung.com. Accessed: Dec. 09, 2026. [Online]. Available: https://www.baeldung.com/linux/posix

## Declaración de uso de IA

Para el presente trabajo se declara el uso de herramientas de inteligencia artificial en:
- Revisión de literatura: Gemini NotebookLM para filtrar y validar bibliografía
- Validación de autómatas y gramáticas: Claude, OpenCode, Hermes para revisión visual/semántica y pruebas
- Implementación Python: apoyo en creación de código, agilización de pruebas, detección de casos edge
- Validación de coherencia: revisión técnica y cumplimiento de requisitos del documento