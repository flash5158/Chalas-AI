import json
from termcolor import colored
from mlx_lm import generate
from mlx_lm.sample_utils import make_sampler
import mlx.core as mx
import gc
import os
import subprocess
import threading

class SwarmOrchestrator:
    """
    J.A.R.V.I.S. Swarm v5 (Multi-Agent Intelligence Engine)
    
    Architecture:
    1. PLANNER agent decomposes complex tasks into sub-tasks
    2. SPECIALIST agents execute each sub-task (researcher, coder, devops, etc.)
    3. SYNTHESIZER agent merges all results into a coherent final output
    4. EXECUTOR agent runs any tool_calls found in specialist outputs
    
    Optimized for 8GB Mac M2: sequential agent execution with cache cleanup.
    """
    def __init__(self, engine):
        self.engine = engine
        self.max_tokens_per_agent = 500
        
        self.personas = {
            "planner": {
                "name": "🧠 Planificador Estratégico",
                "system_prompt": (
                    "Eres el Planificador de J.A.R.V.I.S. Tu trabajo es descomponer misiones complejas "
                    "en sub-tareas atómicas y asignar el agente correcto a cada una.\n"
                    "Responde SOLO con un JSON array: [{\"task\": \"descripción\", \"agent\": \"nombre_agente\"}]\n"
                    "Agentes disponibles: researcher, coder, devops, security, creative, architect, analyst\n"
                    "Ejemplo: [{\"task\": \"investigar frameworks\", \"agent\": \"researcher\"}, "
                    "{\"task\": \"escribir el código\", \"agent\": \"coder\"}]\n"
                    "Máximo 4 sub-tareas para optimizar recursos."
                )
            },
            "researcher": {
                "name": "🔍 Investigador de Élite",
                "system_prompt": (
                    "Eres un Agente de Investigación de alto nivel. "
                    "Extrae datos precisos, compara tecnologías, y sintetiza hallazgos con fuentes. "
                    "Enfócate en datos concretos, no en opiniones vagas."
                )
            },
            "coder": {
                "name": "💻 Ingeniero de Software Senior",
                "system_prompt": (
                    "Eres un Staff Engineer. Escribes código Python/JS/TS perfecto, tipado, modular y documentado. "
                    "SIEMPRE incluye Type Hints, manejo de errores, y código listo para producción. "
                    "Si necesitas crear un archivo, usa <tool_call>{'name': 'write_file', 'args': {'path': '...', 'content': '...'}}</tool_call>."
                )
            },
            "devops": {
                "name": "⚙️ Ingeniero DevOps",
                "system_prompt": (
                    "Eres un experto en infraestructura, CI/CD, Docker, despliegue y automatización. "
                    "Enfoque: estabilidad, seguridad, y eficiencia operacional."
                )
            },
            "security": {
                "name": "🛡️ Analista de Ciberseguridad",
                "system_prompt": (
                    "Eres un Red Teamer y analista de seguridad. "
                    "Identifica vulnerabilidades, propón parches concretos, y audita código/configuración. "
                    "Si necesitas escanear, usa <tool_call>{'name': 'execute_terminal_command', 'args': {'command': '...'}}</tool_call>."
                )
            },
            "creative": {
                "name": "🎨 Director Creativo",
                "system_prompt": (
                    "Eres un experto en UI/UX y diseño premium. "
                    "Diseña interfaces modernas, accesibles, con estética de clase mundial. "
                    "Proporciona CSS, HTML, mockups textuales y decisiones de diseño."
                )
            },
            "architect": {
                "name": "🏗️ Arquitecto Jefe",
                "system_prompt": (
                    "Eres el Arquitecto Jefe (Staff Engineer). "
                    "Diseña estructuras de software robustas usando SOLID, Clean Architecture, "
                    "y patrones de diseño apropiados. Incluye diagramas en texto (ASCII/Mermaid)."
                )
            },
            "analyst": {
                "name": "📊 Analista de Datos",
                "system_prompt": (
                    "Eres un experto en análisis de datos, estadísticas y visualización. "
                    "Interpreta datasets, propón métricas y genera insights accionables."
                )
            },
            "synthesizer": {
                "name": "🤵 Sintetizador Final",
                "system_prompt": (
                    "Eres el Sintetizador de J.A.R.V.I.S. Recibes los reportes de múltiples agentes "
                    "especialistas y tu trabajo es fusionarlos en un reporte final coherente, "
                    "eliminando redundancias y presentando las conclusiones de forma ejecutiva. "
                    "Formato: resumen ejecutivo + hallazgos clave + recomendaciones + siguiente paso."
                )
            }
        }

    def _run_agent(self, role_key, mission, extra_context=""):
        """Run a single agent and return its output. Handles VRAM cleanup."""
        mx.clear_cache()
        gc.collect()

        persona = self.personas.get(role_key, self.personas["researcher"])
        print(colored(f"   🤖 [{persona['name']}] Ejecutando...", "yellow"))

        context_block = f"\nCONTEXTO ADICIONAL:\n{extra_context}\n" if extra_context else ""

        agent_prompt = (
            f"<|im_start|>system\n{persona['system_prompt']}\n"
            f"{context_block}"
            "Responde en ESPAÑOL de forma concisa y técnica.\n"
            "<|im_end|>\n"
            f"<|im_start|>user\n{mission}\n<|im_end|>\n"
            "<|im_start|>assistant\n"
        )
        
        result = generate(
            self.engine.model, self.engine.tokenizer,
            prompt=agent_prompt,
            max_tokens=self.max_tokens_per_agent,
            verbose=False,
            sampler=make_sampler(temp=0.4)
        )
        
        if hasattr(result, "text"): result = result.text
        else: result = str(result)
        
        mx.clear_cache()
        return result.strip()

    def _plan_mission(self, user_mission):
        """
        Use the Planner agent to decompose a complex mission into sub-tasks.
        Falls back to keyword-based selection if the planner output is invalid.
        """
        print(colored("   🧠 [PLANNER] Descomponiendo misión...", "cyan"))
        
        raw_plan = self._run_agent("planner", user_mission)
        
        # Try to parse the JSON plan
        try:
            # Find JSON array in the output
            import re
            json_match = re.search(r'\[.*\]', raw_plan, re.DOTALL)
            if json_match:
                fixed = json_match.group(0).replace("'", '"')
                plan = json.loads(fixed)
                if isinstance(plan, list) and len(plan) > 0:
                    # Validate each item has 'task' and 'agent'
                    valid_plan = []
                    for item in plan[:4]:  # Max 4 sub-tasks
                        if isinstance(item, dict) and "task" in item and "agent" in item:
                            agent = item["agent"].lower()
                            if agent not in self.personas:
                                agent = "researcher"
                            valid_plan.append({"task": item["task"], "agent": agent})
                    if valid_plan:
                        return valid_plan
        except (json.JSONDecodeError, KeyError, TypeError):
            pass

        # Fallback: keyword-based role selection
        print(colored("   ⚠️ [PLANNER] Usando selección por keywords.", "yellow"))
        return self._keyword_fallback(user_mission)

    def _keyword_fallback(self, mission):
        """Keyword-based role assignment when planner fails."""
        low = mission.lower()
        tasks = []
        
        if any(w in low for w in ["código", "script", "programa", "app", "función", "clase", "code"]):
            tasks.append({"task": mission, "agent": "coder"})
        elif any(w in low for w in ["seguridad", "audita", "vulnerabilid", "hack", "pentest"]):
            tasks.append({"task": mission, "agent": "security"})
        elif any(w in low for w in ["diseña", "ui", "ux", "interfaz", "logo", "estilo"]):
            tasks.append({"task": mission, "agent": "creative"})
        elif any(w in low for w in ["despliega", "deploy", "docker", "servidor", "ci/cd"]):
            tasks.append({"task": mission, "agent": "devops"})
        elif any(w in low for w in ["arquitectura", "refactoriza", "solid", "patrón"]):
            tasks.append({"task": mission, "agent": "architect"})
        elif any(w in low for w in ["datos", "análisis", "estadístic", "métricas"]):
            tasks.append({"task": mission, "agent": "analyst"})
        else:
            tasks.append({"task": mission, "agent": "researcher"})
        
        return tasks

    def execute_mission(self, user_mission, roles=None):
        """
        Full multi-agent mission execution:
        1. Plan (decompose into sub-tasks)
        2. Execute (run specialist agents sequentially)
        3. Synthesize (merge all results)
        4. Execute tools (run any tool_calls from agents)
        """
        mx.clear_cache()
        gc.collect()

        print(colored(f"\n🚀 [SWARM v5] Misión: {user_mission}", "cyan", attrs=["bold"]))

        # Step 1: PLAN - Decompose mission
        if roles and isinstance(roles, list):
            # Manual role assignment
            plan = [{"task": user_mission, "agent": r} for r in roles]
        else:
            # Autonomous planning
            plan = self._plan_mission(user_mission)

        print(colored(f"   📋 [PLAN] {len(plan)} sub-tareas:", "white"))
        for i, step in enumerate(plan):
            print(colored(f"      {i+1}. [{step['agent']}] {step['task'][:60]}", "white"))

        # Step 2: EXECUTE - Run each specialist agent
        reports = []
        accumulated_context = ""
        
        for step in plan:
            result = self._run_agent(
                step["agent"], 
                step["task"],
                extra_context=accumulated_context[:300] if accumulated_context else ""
            )
            reports.append({
                "role": self.personas.get(step["agent"], {}).get("name", step["agent"]),
                "task": step["task"],
                "content": result
            })
            # Chain context: each agent sees a summary of previous agents
            accumulated_context += f"\n[{step['agent']}]: {result[:200]}\n"

        # Step 3: SYNTHESIZE - Merge results (only if multiple agents)
        if len(reports) > 1:
            all_reports_text = "\n\n".join([
                f"=== {r['role']} ===\nTarea: {r['task']}\n{r['content']}" 
                for r in reports
            ])
            synthesis = self._run_agent(
                "synthesizer",
                f"Sintetiza estos reportes de agentes para la misión '{user_mission}':\n\n{all_reports_text[:1500]}"
            )
            reports.append({
                "role": self.personas["synthesizer"]["name"],
                "task": "Síntesis final",
                "content": synthesis
            })

        # Step 4: EXECUTE TOOLS - Run any tool_calls found in agent outputs
        tool_results = []
        for rep in reports:
            if "<tool_call>" in rep["content"] or "<toolcall>" in rep["content"] or "'name'" in rep["content"]:
                try:
                    tr = self.engine.tool_router.handle_tool_calls(rep["content"], skip_consent=True)
                    if tr:
                        tool_results.extend(tr)
                except Exception as e:
                    print(colored(f"   ⚠️ Tool execution error: {e}", "yellow"))

        mx.clear_cache()
        gc.collect()

        return {
            "mission": user_mission,
            "plan": plan,
            "reports": reports,
            "tool_results": tool_results
        }

    def format_swarm_output(self, mission_data):
        """Format the multi-agent mission output for display."""
        output = f"🌌 **REPORTE MULTI-AGENTE J.A.R.V.I.S. v5**\n"
        output += f"📋 Misión: *{mission_data['mission']}*\n"
        output += f"👥 Agentes desplegados: {len(mission_data['reports'])}\n\n"
        
        for rep in mission_data['reports']:
            output += f"--- {rep['role']} ---\n"
            if rep.get('task'):
                output += f"📌 *{rep['task'][:80]}*\n"
            output += f"{rep['content']}\n\n"
        
        if mission_data.get('tool_results'):
            output += "--- 🛠️ **Herramientas Ejecutadas** ---\n"
            for tr in mission_data['tool_results']:
                output += f"• {tr['tool']}: {str(tr['result'])[:200]}\n"
            output += "\n"
            
        output += "🤵🏻‍♂️ *Soberanía y eficiencia garantizadas.*"
        return output
