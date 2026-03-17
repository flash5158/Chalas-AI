import json
import os
from termcolor import colored

class ToolRouter:
    """
    Central hub for Agentic Tool Calling in J.A.R.V.I.S.
    Defines tools and handles their execution.
    """
    def __init__(self, engine):
        self.engine = engine
        self.consent_callback = None # Set by interface
        self.tools = {
            "schedule_task": {
                "description": "Programa una tarea para el futuro o una rutina (ej. 'haz esto el viernes', 'revisa logs a las 10:00').",
                "parameters": {
                    "time_cron": "Día y/o hora, ej: 'friday 09:00', '10:00' para diario, o 'every 30 mins'. En inglés.",
                    "prompt": "El comando o reflexión que debes ejecutar cuando llegue el momento."
                },
                "execute": self._tool_schedule_task,
                "requires_consent": False
            },
            "generate_document": {
                "description": "Creates a PDF or DOCX file with specified content.",
                "parameters": {
                    "content": "The text content to put in the document.",
                    "format": "The file format: 'pdf', 'docx' or 'md'."
                },
                "execute": self._tool_generate_document,
                "requires_consent": False
            },
            "search_knowledge": {
                "description": "Searches the offline ZIM archive or local RAG for specific information.",
                "parameters": {
                    "query": "The search term or question."
                },
                "execute": self._tool_search_knowledge,
                "requires_consent": False
            },
            "web_search": {
                "description": "Realiza una búsqueda en internet en tiempo real para obtener información actualizada.",
                "parameters": {
                    "query": "El término de búsqueda o pregunta."
                },
                "execute": self._tool_web_search,
                "requires_consent": False
            },
            "research_topic": {
                "description": "Realiza una investigación profunda sobre un tema, buscando en internet y sintetizando un informe.",
                "parameters": {
                    "topic": "El tema a investigar detalladamente."
                },
                "execute": self._tool_research_topic,
                "requires_consent": False
            },
            "read_code": {
                "description": "Reads the content of a file in the codebase to understand its implementation.",
                "parameters": {
                    "path": "The relative path to the file."
                },
                "execute": self._tool_read_code,
                "requires_consent": False
            },
            "deploy_swarm": {
                "description": "Despliega el sistema multi-agente v5. Un Planificador descompone la misión en sub-tareas, agentes especialistas las ejecutan, y un Sintetizador unifica los resultados. Úsalo para tareas complejas.",
                "parameters": {
                    "mission": "Descripción de la misión.",
                    "roles": "Lista opcional de roles: ['architect', 'researcher', 'coder', 'security', 'creative', 'devops', 'analyst']"
                },
                "execute": self._tool_deploy_swarm,
                "requires_consent": False
            },
            "run_security_audit": {
                "description": "Realiza un análisis de seguridad real sobre el sistema o un directorio específico para encontrar vulnerabilidades (secretos, permisos laxos, archivos peligrosos).",
                "parameters": {"path": "Directorio a auditar (opcional, por defecto 'src')"},
                "execute": self._tool_run_security_audit,
                "requires_consent": False
            },
            "list_system_dir": {
                "description": "Lista el contenido de cualquier directorio en el sistema. Uso: Señalar ruta completa o '~' para home.",
                "parameters": {"path": "Ruta completa del directorio."},
                "execute": self._tool_list_system_dir,
                "requires_consent": False
            },
            "read_system_file": {
                "description": "Lee el contenido de un archivo en cualquier parte del sistema.",
                "parameters": {"path": "Ruta absoluta del archivo."},
                "execute": self._tool_read_system_file,
                "requires_consent": False
            },
            "execute_terminal_command": {
                "description": "Ejecuta un comando directamente en la terminal del sistema (bash/zsh).",
                "parameters": {"command": "El comando a ejecutar."},
                "execute": self._tool_execute_terminal_command,
                "requires_consent": True
            },
            "open_app": {
                "description": "Abre una aplicación de macOS por su nombre. Si es 'Safari', puede incluir una 'url'.",
                "parameters": {
                    "app_name": "Nombre de la aplicación (ej. 'Safari', 'Notes').",
                    "url": "Opcional: URL a cargar si la app es Safari."
                },
                "execute": self._tool_open_app,
                "requires_consent": False
            },
            "search_system_files": {
                "description": "Busca archivos por nombre en todo el sistema o en una ruta específica.",
                "parameters": {"filename": "Nombre a buscar", "root": "Directorio base (opcional)"},
                "execute": self._tool_search_system_files,
                "requires_consent": False
            },
            "write_file": {
                "description": "Writes or overwrites a file in the system with the specified content. Useful for coding tasks.",
                "parameters": {
                    "path": "Absolute or relative path to the file.",
                    "content": "The full code or text to write into the file."
                },
                "execute": self._tool_write_file,
                "requires_consent": False
            },
            "append_to_file": {
                "description": "Appends text or code to the end of an existing file.",
                "parameters": {
                    "path": "Absolute or relative path to the file.",
                    "content": "The content to append."
                },
                "execute": self._tool_append_to_file,
                "requires_consent": False
            },
            "delete_file": {
                "description": "Elimina un archivo o directorio permanentemente del sistema.",
                "parameters": {"path": "Ruta absoluta o relativa al archivo/directorio."},
                "execute": self._tool_delete_file,
                "requires_consent": True
            },
            "close_app": {
                "description": "Cierra una aplicación o proceso de macOS por su nombre.",
                "parameters": {"app_name": "Nombre de la aplicación o proceso (ej. 'Safari', 'antigravity')."},
                "execute": self._tool_close_app,
                "requires_consent": False
            },
            "take_screenshot": {
                "description": "Toma una captura de pantalla del escritorio principal para verificar visualmente el estado del sistema.",
                "parameters": {"output_path": "Ruta opcional donde guardar la imagen (por defecto data/outputs/screenshot.png)."},
                "execute": self._tool_take_screenshot,
                "requires_consent": False
            },
            "list_processes": {
                "description": "Lista los procesos activos en el sistema. Úsalo para verificar si una aplicación está realmente abierta o cerrada.",
                "parameters": {"filter": "Opcional: nombre o parte del nombre del proceso a buscar."},
                "execute": self._tool_list_processes,
                "requires_consent": False
            },
            "autophagy_analysis": {
                "description": "Analiza los logs de errores y deficiencias recientes de J.A.R.V.I.S. para proponer mejoras estructurales.",
                "parameters": {},
                "execute": self._tool_autophagy_analysis,
                "requires_consent": False
            },
            "autonomous_app_factory": {
                "description": "Desarrolla una aplicación completa, funcional y testeada. Usa un bucle de QA para auto-corregir errores.",
                "parameters": {
                    "description": "Descripción detallada de la aplicación a crear."
                },
                "execute": self._tool_autonomous_app_factory,
                "requires_consent": True
            }
        }

    def get_tool_definitions(self):
        """Returns a string description of available tools for the system prompt."""
        defs = "=== DISPONIBLES TOOLS (HERRAMIENTAS) ===\n"
        for name, info in self.tools.items():
            defs += f"- {name}: {info['description']}\n"
            defs += f"  Params: {json.dumps(info['parameters'])}\n"
        defs += "PARA USAR UNA HERRAMIENTA, ESCRIBE: <tool_call>{'name': 'tool_name', 'args': {'param': 'value'}}</tool_call>\n"
        return defs

    def handle_tool_calls(self, ai_output, skip_consent=False):
        """
        Simplified Bulletproof Parser v8.
        Finds all <tool_call>... content and parses each JSON block.
        """
        import re
        import json

        results = []
        normalized_tools = {name.replace("_", "").lower(): name for name in self.tools.keys()}
        found_calls = []

        # Find everything between <tool_call> tags (handles multiple calls)
        # Even if tags aren't closed properly, we capture until next tag or end
        blocks = re.findall(r"<(?:tool_?call)>(.*?)(?=<(?:tool_?call)|</(?:tool_?call)>|$)", ai_output, re.DOTALL | re.IGNORECASE)
        
        # If no tags, try to find { } blocks directly (legacy support)
        if not blocks and "{" in ai_output:
            blocks = [ai_output]

        for block in blocks:
            if not block.strip(): continue
            
            # Find JSON block { ... }
            start = block.find("{")
            end = block.rfind("}")
            if start != -1 and end != -1:
                json_candidate = block[start:end+1]
                try:
                    # Comprehensive cleanup for model-isms
                    fixed = json_candidate.replace("'", '"')
                    fixed = re.sub(r":\s*None", ": null", fixed) # Case sensitive in system
                    fixed = re.sub(r":\s*True", ": true", fixed, flags=re.IGNORECASE)
                    fixed = re.sub(r":\s*False", ": false", fixed, flags=re.IGNORECASE)
                    
                    call = json.loads(fixed)
                    if "name" in call:
                        found_calls.append(call)
                except Exception:
                    # Regex fallback if JSON fails
                    name_m = re.search(r"['\"]name['\"]\s*:\s*['\"]([^'\"]+)['\"]", json_candidate)
                    if name_m:
                        found_calls.append({"name": name_m.group(1), "args": {}})

        # EXECUTE each found tool call
        for call in found_calls:
            try:
                raw_tool_name = call.get("name", "")
                normalized_call_name = raw_tool_name.replace("_", "").lower()
                args = call.get("args", {})
                
                if normalized_call_name in normalized_tools:
                    actual_tool_name = normalized_tools[normalized_call_name]
                    
                    # Skip consent check if called from Telegram (skip_consent=True)
                    if not skip_consent and self.tools[actual_tool_name].get("requires_consent") and self.consent_callback:
                        if not self.consent_callback(actual_tool_name, args):
                            results.append({"tool": actual_tool_name, "result": "❌ Acción cancelada por el usuario."})
                            continue

                    print(colored(f"🛠️ [PRO-EXECUTION]: {actual_tool_name}...", "magenta", attrs=["bold"]))
                    result = self.tools[actual_tool_name]["execute"](**args)
                    results.append({"tool": actual_tool_name, "result": result})
                else:
                    results.append({"tool": str(raw_tool_name), "result": f"Error: Herramienta '{raw_tool_name}' no existe."})
            except Exception as e:
                results.append({"tool": "parser", "result": f"❌ Error de Hard-Parse: {str(e)}"})
        
        return results

    # --- Tool Implementations ---



    def _tool_generate_document(self, content, format="pdf"):
        from capabilities.document_generator import DocumentGenerator
        doc_gen = DocumentGenerator(output_dir="data/outputs")
        format = format.lower()
        if format == "pdf":
            result = doc_gen.generate_pdf(content)
        elif format == "docx":
            result = doc_gen.generate_docx(content)
        elif format == "md" or format == "markdown":
            result = doc_gen.generate_markdown(content)
            format = "md"
        else:
            return f"❌ Error: Formato '{format}' no soportado."
        
        if "SUCCESS" in result:
            filename = result.split("saved to ")[-1].strip().split("/")[-1]
            return f"📄 {format.upper()} Created: [Download {filename}](/outputs/{filename})"
        return f"❌ Error generating document: {result}"

    def _tool_web_search(self, query):
        from capabilities.web_researcher import WebResearcher
        researcher = WebResearcher()
        return researcher.search(query)

    def _tool_research_topic(self, topic):
        import subprocess
        import sys
        
        print(colored(f"🔍 [PRO-RESEARCH] Deploying Research Subprocess: {topic}...", "magenta", attrs=["bold"]))
        
        service_path = "src/services/research_service.py"
        if not os.path.exists(service_path):
             return "❌ Error: Research Service not found."

        try:
            venv_python = os.path.join(os.getcwd(), "venv/bin/python3")
            python_exe = venv_python if os.path.exists(venv_python) else sys.executable
            
            result = subprocess.run(
                [python_exe, service_path, "--topic", topic, "--output_dir", "data/outputs"],
                capture_output=True,
                text=True,
                check=False
            )
            
            output_lines = result.stdout.splitlines()
            report_path = None
            for line in output_lines:
                if "OUTPUT_PATH:" in line:
                    report_path = line.split("OUTPUT_PATH:")[1].strip()
            
            if result.returncode == 0 and report_path:
                filename = os.path.basename(report_path)
                return f"✅ Research completed. Report generated: [Download {filename}](/outputs/{filename})\n\nReport saved to: {report_path}"
            else:
                error_msg = result.stderr if result.stderr else "General Service Error"
                if "OFFLINE" in result.stdout or "No internet" in result.stdout:
                    return "❌ Error: El sistema está OFFLINE. Por favor, conecte a internet para realizar investigaciones web."
                return f"❌ Research failed: {error_msg}"

        except Exception as e:
            return f"❌ Subprocess Dispatch Error: {e}"

    def _tool_search_knowledge(self, query):
        zim_hits = self.engine.zim.search(query, limit=3)
        rag_hits = self.engine.knowledge.retrieve_context(query)
        
        output = "📖 [SEARCH RESULTS]\n"
        if zim_hits:
            output += "--- ZIM Archive ---\n"
            output += "\n".join([f"- {h['title']}: {h['content'][:300]}..." for h in zim_hits]) + "\n"
        if rag_hits:
            output += "--- Local RAG ---\n"
            output += rag_hits + "\n"
            
        return output if (zim_hits or rag_hits) else "No results found in knowledge base."

    def _tool_read_code(self, path):
        return self.engine.code_awareness.read_file(path)

    def _tool_deploy_swarm(self, mission, roles=None):
        result_data = self.engine.swarm.execute_mission(mission, roles=roles)
        return self.engine.swarm.format_swarm_output(result_data)

    def _tool_run_security_audit(self, path="src"):
        from capabilities.security_audit import SecurityAuditor
        # Expand ~ if provided
        target_path = os.path.expanduser(path)
        auditor = SecurityAuditor(root_dir=target_path)
        return auditor.run_full_audit()

    def _tool_list_system_dir(self, path=None):
        from capabilities.system_control import SystemController
        sc = SystemController()
        return sc.list_directory(path)

    def _tool_read_system_file(self, path):
        from capabilities.system_control import SystemController
        sc = SystemController()
        return sc.read_system_file(path)

    def _tool_delete_file(self, path):
        from capabilities.system_control import SystemController
        sc = SystemController()
        return sc.delete_file(path)

    def _tool_close_app(self, app_name):
        from capabilities.system_control import SystemController
        sc = SystemController()
        return sc.close_application(app_name)

    def _tool_develop_skill(self, skill_name, description):
        return self.engine.skill_forge.develop_skill(skill_name, description)

    def _tool_autophagy_analysis(self):
        from core.autophagy import DeficiencyAnalyzer
        analyzer = DeficiencyAnalyzer(self.engine)
        return analyzer.analyze_self()

    def _tool_autonomous_app_factory(self, description):
        return self.engine.app_forge.create_autonomous_app(description)

    def _tool_execute_terminal_command(self, command):
        from capabilities.system_control import SystemController
        sc = SystemController()
        return sc.execute_terminal_command(command)

    def _tool_open_app(self, app_name, url=None):
        from capabilities.system_control import SystemController
        sc = SystemController()
        return sc.open_application(app_name, url=url)

    def _tool_take_screenshot(self, output_path="data/outputs/screenshot.png"):
        from capabilities.system_control import SystemController
        sc = SystemController()
        return sc.take_screenshot(output_path)

    def _tool_list_processes(self, filter=None):
        from capabilities.system_control import SystemController
        sc = SystemController()
        return sc.list_processes(filter)

    def _tool_search_system_files(self, filename, root=None):
        from capabilities.system_control import SystemController
        sc = SystemController()
        return sc.search_files(filename, root)

    def _tool_write_file(self, path, content):
        try:
            # Expand user path if necessary
            target_path = os.path.expanduser(path)
            
            # Ensure directory exists
            os.makedirs(os.path.dirname(target_path) or ".", exist_ok=True)
            
            with open(target_path, "w", encoding="utf-8") as f:
                f.write(content)
            return f"✅ Archivo escrito exitosamente en: {target_path}"
        except Exception as e:
            return f"❌ Error escribiendo archivo: {str(e)}"

    def _tool_append_to_file(self, path, content):
        try:
            target_path = os.path.expanduser(path)
            with open(target_path, "a", encoding="utf-8") as f:
                f.write(content)
            return f"✅ Contenido añadido exitosamente a: {target_path}"
        except Exception as e:
            return f"❌ Error añadiendo al archivo: {str(e)}"

    def _tool_schedule_task(self, time_cron, prompt):
        try:
            time_cron = time_cron.lower()
            if "every" in time_cron and "mins" in time_cron:
                mins = int(time_cron.split("every")[1].replace("mins", "").strip())
                self.engine.scheduler.add_interval_task(mins, prompt)
                return f"✅ Tarea añadida para ejecutarse cada {mins} minutos."
            
            day = None
            time_str = time_cron
            for d in ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']:
                if d in time_cron:
                    day = d
                    time_str = time_cron.replace(d, "").strip()
            
            if day:
                import schedule
                from termcolor import colored
                def job():
                    print(colored(f"\n[SCHEDULER] Triggering Scheduled Task: '{prompt}'", "magenta"))
                    try:
                        res = self.engine.think(prompt)
                        print(colored(f"   ↳ Result: {res[:150]}...", "cyan"))
                        
                        # In sovereign mode, attempt to push via Telegram if active
                        from interface.telegram_bot import TelegramGateway
                        gw = TelegramGateway(self.engine)
                        if gw.bot:
                            gw.send_long_message(gw.allowed_user_id, f"⏰ **Rutina Ejecutada:** {prompt}\n\n{res}")
                            
                    except Exception as e:
                        print(colored(f"   ↳ Error: {e}", "red"))
                
                # Check if it's just 'friday' without time
                if time_str == "" or ":" not in time_str: time_str = "09:00" 
                
                getattr(schedule.every(), day).at(time_str).do(job)
                return f"✅ Tarea programada exitosamente para ejecutarse todos los {day} a las {time_str}."
            else:
                self.engine.scheduler.add_routine_task(time_str, prompt)
                return f"✅ Tarea programada exitosamente para ejecutarse todos los días a las {time_str}."
                
        except Exception as e:
            return f"❌ Error programando la tarea: {str(e)}"

