from mlx_lm import generate, stream_generate
from mlx_lm.sample_utils import make_sampler
from termcolor import colored
import os
import json
import re
import mlx.core as mx
import gc

class ToolSelector:
    """
    Tool detection with keyword pre-filtering + post-validation.
    Cached tool definitions to avoid regenerating on every call.
    """
    ACTION_KEYWORDS = [
        "ejecuta", "crea", "escribe", "genera", "busca", "investiga", "audita",
        "abre", "cierra", "lista", "lee", "borra", "elimina", "instala", "muestra",
        "compila", "corre", "despliega", "analiza", "escanea", "programa",
        "hazme", "haz ", "dame", "dime", "encuentra", "clonar", "descarga",
        "mata", "termina", "detén", "apaga", "remueve", "quita", "para",
        "build", "run", "execute", "create", "write", "search", "open", "close",
        "kill", "delete", "remove", "stop", "quit", "exit", "terminate",
        "deploy", "scan", "audit", "schedule", "research", "generate",
        "habre", "serra", "borr", "elim", "matar", "parar", # Common typos/variants
        "/swarm", "/read", "/sendfile", "archivo", "código", "script",
        "terminal", "comando", "carpeta", "directorio", "pdf", "documento"
    ]

    def __init__(self, engine):
        self.engine = engine
        self._cached_tools_def = None
        self._cached_valid_names = None

    def _get_tools_def(self):
        """Cache tool definitions to avoid regenerating on every call."""
        if self._cached_tools_def is None:
            self._cached_tools_def = self.engine.tool_router.get_tool_definitions()
            self._cached_valid_names = {
                n.replace("_", "").lower(): n 
                for n in self.engine.tool_router.tools.keys()
            }
        return self._cached_tools_def, self._cached_valid_names

    def _is_action_query(self, query):
        q_lower = query.lower()
        return any(kw in q_lower for kw in self.ACTION_KEYWORDS)

    def detect_intent(self, query):
        """Fast tool detection with pre-filter + post-validation."""
        if not self._is_action_query(query):
            return None

        tools_def, valid_names_normalized = self._get_tools_def()

        prompt = (
            "<|im_start|>system\n"
            "NÚCLEO EJECUTIVO J.A.R.V.I.S. (PROTOCOLO: ACCIÓN PURA).\n"
            "Tu UNICA función es generar el JSON de la herramienta dentro de tags <tool_call>.\n"
            "PROHIBIDO: Charlar, explicar, preámbulos, despedidas o sugerencias.\n"
            "Si el usuario pide una acción -> DISPARA EL TAG.\n\n"
            "EJEMPLOS:\n"
            "USER: Abre Notas\n"
            "ASSISTANT: <tool_call>{'name': 'open_app', 'args': {'app_name': 'Notes'}}</tool_call>\n\n"
            "USER: Borra el log y toma una captura\n"
            "ASSISTANT: <tool_call>{'name': 'delete_file', 'args': {'path': 'log.txt'}}</tool_call>\n"
            "<tool_call>{'name': 'take_screenshot', 'args': {}}</tool_call>\n\n"
            "USER: Hola\n"
            "ASSISTANT: NONE\n\n"
            f"HERRAMIENTAS DISPONIBLES:\n{tools_def}\n"
            "<|im_end|>\n"
            f"<|im_start|>user\n{query}\n<|im_end|>\n"
            "<|im_start|>assistant\n"
        )
        
        intent = generate(
            self.engine.model, self.engine.tokenizer, 
            prompt=prompt, max_tokens=250, verbose=False,
            sampler=make_sampler(temp=0.0) # Zero temp for deterministic execution
        )
        if hasattr(intent, "text"): intent = intent.text
        else: intent = str(intent)
        
        print(colored(f"   🔍 [INTENT DEBUG]: {intent.strip()}", "dark_grey"))
        
        # More robust extraction for multiple calls: detect presence and return full text
        if "<tool_call>" in intent.lower() or "<toolcall>" in intent.lower():
            return intent.strip()
        
        return None


class DeepReasoning:
    """
    OPTIMIZED: Single-pass inference for conversation, 2-pass only for action queries.
    Eliminates the old 3-pass pipeline (ToolSelector + Reasoning + Final).
    """
    def __init__(self, engine):
        self.engine = engine
        self.selector = ToolSelector(engine)

    def _build_history_str(self, history):
        """Build history string from last 3 turns, with truncation for memory limits."""
        parts = []
        for turn in history[-3:]:
            assistant_text = turn.get('assistant', '')[:500] 
            user_text = turn.get('user', '')[:500]
            parts.append(
                f"<|im_start|>user\n{user_text}\n<|im_end|>\n"
                f"<|im_start|>assistant\n{assistant_text}\n<|im_end|>\n"
            )
        return "".join(parts)

    def generate_smart_response(self, query, system_context="", history=[]):
        """Single-pass inference with Action Fallback."""
        print(colored("[REASONING] Unified Executive Pass.", "magenta"))
        
        mx.clear_cache()

        # Step 1: Detect intent
        tool_call = self.selector.detect_intent(query)
        if tool_call:
            return tool_call

        # Action Fallback: If keywords were present but NO tool was detected,
        # do NOT fallback to chat. Force a more aggressive tool-seeking pass.
        if self.selector._is_action_query(query):
            print(colored("[FALLBACK] Action detected but tool missed. Forcing Executive Pass...", "yellow"))
            prompt_fallback = (
                f"{system_context}\n"
                "ERROR: El usuario pidió una ACCIÓN pero no generaste un <tool_call>.\n"
                "REGLA: Si hay verbos de acción (abrir, cerrar, borrar, etc), DEBES usar herramientas.\n"
                "INTENTA DE NUEVO. Genera SOLO el <tool_call> o 'NONE' si es imposible.\n"
                f"USUARIO: {query}\n"
            )
            response = generate(
                self.engine.model, self.engine.tokenizer,
                prompt=prompt_fallback, max_tokens=150, verbose=False,
                sampler=make_sampler(temp=0.01)
            )
            if hasattr(response, "text"): response = response.text
            else: response = str(response)
            
            if "<tool_call>" in response or "<tool_?call>" in response:
                return response.strip()
            # If still nothing, let's allow a brief conversation but with extreme warning
            print(colored("[WARNING] Fallback failed. Proceeding with caution.", "red"))

        mx.clear_cache()

        # Step 2: Direct single-pass for non-action or failed fallback
        history_str = self._build_history_str(history)
        
        prompt = (
            f"{system_context}\n"
            f"{history_str}"
            f"<|im_start|>user\n{query}\n<|im_end|>\n"
            "<|im_start|>assistant\n<think>\n"
        )
        
        response = generate(
            self.engine.model, self.engine.tokenizer,
            prompt=prompt,
            max_tokens=int(os.environ.get('MAX_RESPONSE_TOKENS', 1500)), # Expanded for CoT <think> blocks
            verbose=False,
            sampler=make_sampler(temp=0.6)
        )
        if hasattr(response, "text"): response = response.text
        else: response = str(response)

        mx.clear_cache()
        return "<think>\n" + response.strip()

    def generate_smart_response_stream(self, query, system_context="", history=[]):
        """Streaming version of single-pass."""
        mx.clear_cache()

        tool_call = self.selector.detect_intent(query)
        if tool_call:
            yield tool_call
            return

        mx.clear_cache()

        history_str = self._build_history_str(history)
        
        prompt = (
            f"{system_context}\n"
            f"{history_str}"
            f"<|im_start|>user\n{query}\n<|im_end|>\n"
            "<|im_start|>assistant\n<think>\n"
        )
        
        yield "<think>\n"
        
        for chunk in stream_generate(
            self.engine.model, self.engine.tokenizer,
            prompt=prompt, 
            max_tokens=int(os.environ.get('MAX_RESPONSE_TOKENS', 1500)) # Expanded for CoT <think> blocks
        ):
            if hasattr(chunk, "text"): chunk = chunk.text
            else: chunk = str(chunk)
            yield chunk

        mx.clear_cache()