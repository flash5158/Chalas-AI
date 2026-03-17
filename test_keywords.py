KEYWORDS = [
    "ejecuta", "crea", "escribe", "genera", "busca", "investiga", "audita",
    "abre", "cierra", "lista", "lee", "borra", "elimina", "instala", "muestra",
    "compila", "corre", "despliega", "analiza", "escanea", "programa",
    "hazme", "haz ", "dame", "dime", "encuentra", "clonar", "descarga",
    "mata", "termina", "detén", "apaga", "remueve", "quita", "para",
    "build", "run", "execute", "create", "write", "search", "open", "close",
    "kill", "delete", "remove", "stop", "quit", "exit", "terminate",
    "deploy", "scan", "audit", "schedule", "research", "generate",
    "/swarm", "/read", "/sendfile", "archivo", "código", "script",
    "terminal", "comando", "carpeta", "directorio", "pdf", "documento"
]

def test(query):
    q_lower = query.lower()
    matches = [kw for kw in KEYWORDS if kw in q_lower]
    print(f"Query: '{query}' -> Match: {len(matches)>0} (Keywords: {matches})")

test("Cierra antigravity")
test("hola")
test("borra el log")
test("cierra")
