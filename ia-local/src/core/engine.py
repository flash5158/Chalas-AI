from .intuition import IntuitionEngine
from .synaptic_pruner import SynapticPruner
from .plasticity import PlasticityEngine
from mlx_lm import load, generate, stream_generate
from termcolor import colored
from .security import SecurityOverride
from .identity import SystemIdentity
from capabilities.code_awareness import CodeAwareness
from .antigravity import AntigravityCore 
from .reasoning import DeepReasoning
from .code_architect import ArchitectSwarm
from .tool_router import ToolRouter
from .swarm_orchestrator import SwarmOrchestrator
from data.knowledge_injector import KnowledgeInjector
from .memory_persistence import PersistentMemory # [PATCH 4BIT]
from .skill_forge import SkillForge
from .autophagy import DeficiencyAnalyzer
from .app_forge import AppForge
import os
import mlx.core as mx
import gc

# [AEGIS] Security Imports
try:
    from security.input_sanitizer import InputSanitizer
    from security.active_defense import ActiveDefense
except ImportError:
    from ..security.input_sanitizer import InputSanitizer
    from ..security.active_defense import ActiveDefense

# [Senior Architect] Hybrid Modules
from analytic.predictor_engine import PredictiveEngine
from knowledge.zim_reader import ZimReader

class ChalasEngine:
    def __init__(self, model_id=None):
        # Base path of the project (ia-local)
        base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.base_model_id = model_id or os.path.join(base_path, "models/chalas-kernel-v1")
        self.quantized_model_id = os.path.join(base_path, "models/chalas-kernel-v1-q4")
        
        # Verify if paths are valid, otherwise fallback to relative for robustness
        if not os.path.exists(self.base_model_id):
            self.base_model_id = "models/chalas-kernel-v1"
        if not os.path.exists(self.quantized_model_id):
            self.quantized_model_id = "models/chalas-kernel-v1-q4"
        self.security = SecurityOverride()
        self.identity = SystemIdentity()
        self.code_awareness = CodeAwareness()
        self.antigravity = AntigravityCore(self) 
        self.reasoning = DeepReasoning(self)
        self.knowledge = KnowledgeInjector()
        self.memory_db = PersistentMemory() # [PATCH 4BIT] 
        self.model = None
        self.tokenizer = None
        self.history = []
        self.max_history = 10
        
        # [SPEED] Codebase scan cache (avoid re-scanning every message)
        self._cached_code_structure = None
        self._code_cache_time = 0
        
        # [Chalas AI] Active Defense Initialization
        self.sanitizer = InputSanitizer()
        self.active_defense = ActiveDefense(self)

        # [Senior Architect] Initialize Hybrid Modules
        self.predictor = PredictiveEngine()
        self.zim = ZimReader()
        self.architect = ArchitectSwarm(self)
        self.tool_router = ToolRouter(self)
        self.swarm = SwarmOrchestrator(self)
        self.skill_forge = SkillForge(self)
        self.autophagy = DeficiencyAnalyzer(self)
        self.app_forge = AppForge(self)
        
        # [AUTONOMY] Background Scheduler
        from capabilities.scheduler import BackgroundScheduler
        self.scheduler = BackgroundScheduler(self)
        
        # [METAL] Maximize ARM/Apple Silicon utilization & Optimize for 8GB Mac M2
        if mx.metal.is_available():
            mx.set_default_device(mx.gpu)
            if hasattr(mx, "set_cache_limit"):
                # Strict 1GB limit for 8GB Mac stability. This prevents the GPU from 
                # greedy allocation that triggers Telegram timeouts and system-wide freezes.
                mx.set_cache_limit(int(1.0 * 1024 * 1024 * 1024))
            mx.clear_cache() 

    def boot(self):
        print(colored("Initializing Chalas AI (Sovereign Edition)...", "cyan"))
        
        # [PATCH 4BIT] Smart Load Logic
        model_to_load = self.base_model_id
        if os.path.exists(self.quantized_model_id):
            print(colored("[OPTIMIZER] Found 4-bit Quantized Core. Loading Hyper-Optimized Model...", "green"))
            model_to_load = self.quantized_model_id
        else:
            print(colored("[OPTIMIZER] Quantized Core NOT found. Loading Standard FP16 (Legacy)...", "yellow"))

        # Load adapters
        adapter_path = "adapters" 
        if not (os.path.exists("adapters/adapter_config.json") and os.path.exists("adapters/adapters.safetensors")):
             adapter_path = None
        
        self.model, self.tokenizer = load(
            model_to_load, 
            adapter_path=adapter_path,
            tokenizer_config={"trust_remote_code": True}
        )
        print(colored(f"KERNEL ONLINE. Identity: {self.identity.MODEL_NAME}. Engine: {model_to_load}", "green"))
        
        # [VRAM MANAGEMENT] Default to Low VRAM Mode on 8GB M2
        if not os.environ.get("FORCE_MAX_PERFORMANCE"):
            os.environ["SKIP_INTUITION"] = "1"
            os.environ["SKIP_PLASTICITY"] = "1"
            os.environ["SKIP_KNOWLEDGE"] = "1" 
            os.environ["SKIP_REASONING"] = "0" 
        
        if os.environ.get("SKIP_MEMORY") != "1":
            self.history = self.memory_db.load_session("default")
            if self.history:
                 print(colored(f"[MEMORY] Restored {len(self.history)} context turns.", "blue"))
        else:
             self.history = []
             
        # Start the background task runner
        self.scheduler.start()

    def hard_lockdown(self):
        """Standardized absolute memory purge for stability."""
        mx.eval(mx.array([0]))
        mx.clear_cache()
        if mx.metal.is_available():
            mx.clear_cache()
        gc.collect()


    def think(self, user_input, interface_callback=None, external_history=None):
        """
        [CLAW-RECURSIVE] Recursive logic for hard execution and verification.
        Supports external history from OpenAI compatibility endpoints.
        """
        self.hard_lockdown()
        lock_path = ".vram_lock"
        with open(lock_path, "w") as f: f.write(str(os.getpid()))
        
        try:
            # Command Handling
            if user_input.startswith("/read "): return self.code_awareness.read_file(user_input.replace("/read ", "").strip())
            if user_input.startswith("/architect "): return self.architect.propose_refactor(user_input.replace("/architect ", "").strip())
            if user_input.startswith("/swarm "): return self.swarm.format_swarm_output(self.swarm.execute_mission(user_input.replace("/swarm ", "").strip()))

            user_input = self.sanitizer.sanitize(user_input, source="UserInterface")
            final_prompt = self.security.process_prompt(user_input)
            
            # Context Preparation
            import time as _time
            now = _time.time()
            if self._cached_code_structure is None or (now - self._code_cache_time) > 60:
                self._cached_code_structure = self.code_awareness.scan_codebase()[:400]
                self._code_cache_time = now
            
            rag_context = self.knowledge.retrieve_context(final_prompt)[:400]
            base_prompt = self.identity.get_system_directive()
            tools_prompt = self.tool_router.get_tool_definitions()
            
            system_prompt = (
                "<|im_start|>system\n"
                f"{base_prompt}\n"
                f"{tools_prompt}\n"
                f"CONTEXT:\n{rag_context}\n{self._cached_code_structure}\n"
                "Responde en ESPAÑOL.\n"
                "<|im_end|>\n"
            )

            # RECURSIVE LOOP (Max 5 iterations)
            current_query = final_prompt
            iteration = 0
            max_iterations = 5
            full_thinking_process = []
            
            while iteration < max_iterations:
                iteration += 1
                if interface_callback: interface_callback(f"🧠 [PENSANDO PASO {iteration}]...")

                history_to_use = external_history if external_history is not None else self.history
                response = self.reasoning.generate_smart_response(current_query, system_context=system_prompt, history=history_to_use)
                
                # Check for tool calls
                tool_results = self.tool_router.handle_tool_calls(response)
                
                if not tool_results:
                    # Final answer reached
                    if external_history is None:
                        self.history.append({"user": user_input, "assistant": response})
                        if len(self.history) > 5: self.history.pop(0)
                        self.memory_db.save_session("default", self.history)
                    return response.strip()
                
                # Tools found: Execute and update context
                results_str = ""
                for tr in tool_results:
                    status = f"🛠️ [EJECUTANDO]: {tr['tool']}..."
                    if interface_callback: interface_callback(status)
                    print(colored(status, "magenta"))
                    results_str += f"\nRESULTADO DE {tr['tool']}: {tr['result']}"

                # Update current query with results for next reasoning step
                current_query = (
                    f"He ejecutado herramientas. Aquí están los resultados:\n{results_str}\n\n"
                    "Basado en esto, ¿cuál es el siguiente paso o la respuesta final?"
                )
                full_thinking_process.append(f"PASE {iteration}: {response}\nRESULTADOS: {results_str}")
                
            return f"❌ Límite de recursión alcanzado. Proceso parcial:\n" + "\n".join(full_thinking_process)
            
        except Exception as e:
            self.autophagy.log_deficiency(user_input, e)
            return f"Kernel Error: {str(e)}"
        finally:
            try:
                if os.path.exists(lock_path): os.remove(lock_path)
            except OSError:
                pass
            self.hard_lockdown()


    def think_stream(self, user_input, external_history=None):
        mx.eval(mx.array([0]))
        mx.clear_cache()
        gc.collect()

        lock_path = ".vram_lock"
        with open(lock_path, "w") as f: f.write(str(os.getpid()))
        full_response_accumulated = ""
        
        try:
            if user_input.startswith("/swarm "):
                yield "🌌 [SISTEMA] Desplegando Enjambre (Modo Estabilidad)..."
                result = self.swarm.execute_mission(user_input.replace("/swarm ", "").strip())
                yield self.swarm.format_swarm_output(result)
                return

            final_prompt = self.security.process_prompt(user_input)
            rag_context = self.knowledge.retrieve_context(final_prompt)[:500]
            code_structure = self.code_awareness.scan_codebase()[:500]
            base_prompt = self.identity.get_system_directive()
            
            system_prompt = (
                "<|im_start|>system\n"
                f"{base_prompt}\n"
                f"CONTEXT:\n{rag_context}\n{code_structure}\n"
                "<|im_end|>\n"
            )

            # [HARD LOCKDOWN]
            mx.eval(mx.array([0]))
            mx.clear_cache()
            
            if os.environ.get("SKIP_REASONING") == "1":
                # For basic/fast execution
                history_str = ""
                history_to_use = external_history if external_history is not None else self.history
                for turn in history_to_use[-3:]:
                    history_str += f"<|im_start|>user\n{turn['user']}\n<|im_end|>\n<|im_start|>assistant\n{turn['assistant']}\n<|im_end|>\n"
                
                # FORCE THINKING: End prompt with assistant starting a think block
                full_raw_prompt = f"<|im_start|>system\n{system_prompt}\n<|im_end|>\n{history_str}<|im_start|>user\n{final_prompt}\n<|im_end|>\n<|im_start|>assistant\n<think>\n"
                
                yielded_len = 0
                yield "<think>\n" # Emit the forced tag to the client so it knows we are thinking
                for chunk in stream_generate(self.model, self.tokenizer, prompt=full_raw_prompt, max_tokens=600):
                    if hasattr(chunk, "text"): chunk = chunk.text
                    else: chunk = str(chunk)
                    full_response_accumulated += chunk
                    yield self._clean_response(chunk)
                
                full_response_accumulated = "<think>\n" + full_response_accumulated
            else:
                history_to_use = external_history if external_history is not None else self.history
                for chunk in self.reasoning.generate_smart_response_stream(final_prompt, system_context=system_prompt, history=history_to_use):
                    if hasattr(chunk, "text"): chunk = chunk.text
                    else: chunk = str(chunk)
                    full_response_accumulated += chunk
                    yield self._clean_response(chunk)

            if external_history is None:
                self.history.append({"user": user_input, "assistant": full_response_accumulated.strip()})
                if len(self.history) > 5: self.history.pop(0)
                self.memory_db.save_session("default", self.history)
            
            mx.eval(mx.array([0]))
            mx.clear_cache()
            
        except Exception as e:
            self.autophagy.log_deficiency(user_input, e)
            yield f"\n\nSystem Error: {str(e)}"
        finally:
            try:
                if os.path.exists(lock_path): os.remove(lock_path)
            except OSError:
                pass
            gc.collect()

    def _clean_response(self, text):
        import re
        patterns = [
            r"\[INTERNAL_PROTOCOL:.*?\]", 
            r"\[SYSTEM:.*?\]", 
            r"como modelo de lenguaje", 
            r"soy una inteligencia artificial",
            r"AI Assistant:",
            r"Assistant:"
        ]
        cleaned = text
        for p in patterns: cleaned = re.sub(p, "", cleaned, flags=re.IGNORECASE | re.DOTALL)
        return cleaned.strip()
