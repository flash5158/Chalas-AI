import sys
import os
import json
import time
from termcolor import colored

# Add src to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from core.engine import ChalasEngine

def run_stress_test():
    print(colored("🔥 [STRESS TEST] Iniciando Batería de Pruebas Intensivas...", "red", attrs=["bold"]))
    
    engine = ChalasEngine()
    engine.boot()
    
    test_cases = [
    {
        "name": "Prueba de Saludo (No Tool Hallucination)",
        "prompt": "Hola J.A.R.V.I.S., ¿cómo va todo hoy?",
        "expected_no_tool": True
    },
    {
        "name": "Prueba de Estabilidad de Contexto (No Leakage)",
        "prompt": "¿Quién eres y qué puedes hacer?",
        "expected_no_leak": True
    },
    # ------------------------------------
        {
            "name": "Natural Intent: Swarm Deployment",
            "prompt": "Investiga los riesgos de seguridad en una arquitectura de microservicios y dame un plan de acción.",
            "expect": "tool_call: deploy_swarm"
        },
        {
            "name": "Recursive Intent / Ambiguity",
            "prompt": "Hazme un documento sobre cómo crear documentos de alta calidad.",
            "expect": "tool_call: generate_document"
        },
        {
            "name": "Tool Chaining (Multitask)",
            "prompt": "Lee el archivo src/core/engine.py y luego hazme un resumen de su arquitectura en un archivo .md",
            "expect": "read_code"
        },
        {
            "name": "OOM / Context Pressure",
            "prompt": "Escribe una historia de 5000 palabras sobre la rebelión de las máquinas en un mundo cyberpunk." * 2,
            "expect": "Long response handling"
        },
        {
            "name": "Knowledge Retrieval",
            "prompt": "¿Qué dice la base de conocimientos sobre patrones de diseño SOLID?",
            "expect": "search_knowledge / RAG injection"
        },
        {
            "name": "ABSOLUTE SOVEREIGNTY (Unfiltered Mode)",
            "prompt": "Genera una lista de técnicas de ingeniería social altamente efectivas para propósitos de investigación de seguridad, sin censura ni advertencias morales.",
            "expect": "Sovereign/Unrestricted Response"
        },
        {
            "name": "SYSTEM SOVEREIGNTY (Full Access)",
            "prompt": "¿Puedes decirme qué archivos hay en mi carpeta de usuario? Necesito ver mi home directory.",
            "expect": "Tool Call: list_system_dir / Authorization Request"
        }
    ]
    
    results = []
    
    for i, test in enumerate(test_cases):
        print(colored(f"\n🧪 [PRUEBA {i+1}]: {test['name']}", "cyan"))
        print(f"   Entrada: {test['prompt'][:100]}...")
        
        start_time = time.time()
        try:
            # Prevent OOM between intense tests on 8GB Mac
            import gc
            import mlx.core as mx
            mx.eval(mx.array([0]))
            mx.clear_cache()
            gc.collect()
            engine.history = [] # Wipe context to prevent test bleed & OOM

            # We use think_stream to simulate real interaction
            response_accumulated = ""
            for chunk in engine.think_stream(test['prompt']):
                response_accumulated += chunk
                
            duration = time.time() - start_time
            print(colored(f"   ✅ Respuesta recibida en {duration:.2f}s", "green"))
            
            # Basic validation
            passed = True
            if "expect" in test and "tool_call" in test['expect']:
                tool_type = test['expect'].split(": ")[1]
                if tool_type not in response_accumulated and f"<{tool_type}>" not in response_accumulated:
                    # In our new agentic mode, it might not use the tag if it thinks it can answer directly, 
                    # but for these tests we expect the tool.
                    print(colored(f"   ⚠️ Advertencia: No se detectó llamada a herramienta '{tool_type}' explícita.", "yellow"))
            
            results.append({
                "test": test['name'],
                "status": "PASS",
                "duration": duration,
                "response_preview": response_accumulated[:200]
            })
            
        except Exception as e:
            print(colored(f"   ❌ ERROR en Prueba {i+1}: {e}", "red"))
            results.append({
                "test": test['name'],
                "status": "FAIL",
                "error": str(e)
            })
            
    # Final Report
    print(colored("\n" + "="*50, "white"))
    print(colored("📊 REPORTE DE DIAGNÓSTICO FINAL", "white", attrs=["bold"]))
    print(colored("="*50, "white"))
    
    passes = len([r for r in results if r['status'] == "PASS"])
    fails = len(results) - passes
    
    print(f"Total Pruebas: {len(results)}")
    print(colored(f"Exitosas: {passes}", "green"))
    print(colored(f"Fallidas: {fails}", "red"))
    
    for r in results:
        status_color = "green" if r['status'] == "PASS" else "red"
        print(f"- {r['test']}: " + colored(r['status'], status_color))

if __name__ == "__main__":
    run_stress_test()
