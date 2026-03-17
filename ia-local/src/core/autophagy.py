import os
import json
import re
from termcolor import colored

class DeficiencyAnalyzer:
    """
    Autophagy Engine for J.A.R.V.I.S.
    Analyzes system logs and deficiency reports to identify patterns of failure
    and propose structural improvements or new skills.
    """
    def __init__(self, engine):
        self.engine = engine
        self.logs_dir = "data/logs"
        self.deficiency_log = os.path.join(self.logs_dir, "deficiencies.log")
        self.knowledge_path = "data/knowledge/self_improvement.jsonl"
        self.active = False
        os.makedirs(self.logs_dir, exist_ok=True)
        os.makedirs("data/knowledge", exist_ok=True)

class Autophagy(DeficiencyAnalyzer):
    """Compatibility class for Server integration."""
    def sleep_mode_loop(self):
        """Autonomous loop for self-improvement during sleep mode."""
        import time
        self.active = True
        print(colored("🌙 [SLEEP MODE] Autophagy cycle initiated.", "cyan"))
        while self.active:
            try:
                insight = self.analyze_self()
                with open(self.knowledge_path, "a") as f:
                    f.write(json.dumps({"timestamp": time.time(), "insight": insight}) + "\n")
                time.sleep(3600) # One cycle per hour
            except Exception as e:
                print(f"Error in sleep mode loop: {e}")
                time.sleep(60)

    def log_deficiency(self, context, error, feedback=""):
        """Logs a failure or limitation for future autophagy processing."""
        entry = {
            "timestamp": os.popen("date").read().strip(),
            "context": context[-500:] if context else "N/A",
            "error": str(error),
            "feedback": feedback
        }
        with open(self.deficiency_log, "a") as f:
            f.write(json.dumps(entry) + "\n")
        print(colored(f"🧬 [AUTOPHAGY] Deficiency logged for analysis.", "magenta"))

    def analyze_self(self):
        """Analyzes recent failures to propose improvements."""
        if not os.path.exists(self.deficiency_log):
            return "✅ No se han detectado deficiencias críticas registradas en los logs, Señor."

        with open(self.deficiency_log, "r") as f:
            lines = f.readlines()[-10:] # Analyze last 10 issues
        
        if not lines:
            return "✅ El sistema está operando con eficiencia nominal. Sin deficiencias recientes."

        # Analyze with Engine
        analysis_prompt = (
            "Eres el NÚCLEO DE AUTOFAGIA de J.A.R.V.I.S.\n"
            "Has detectado los siguientes errores/deficiencias en tu ejecución reciente:\n"
            f"{' '.join(lines)}\n\n"
            "TAREA: Analiza estos logs y propón un parche de código o una nueva habilidad (skill) "
            "que resuelva la raíz del problema. Responde con un reporte técnico puro."
        )
        
        print(colored("🧠 [AUTOPHAGY] Initiating Self-Analysis...", "magenta"))
        report = self.engine.think(analysis_prompt)
        return f"🧬 [REPORTE DE AUTOFAGIA]:\n\n{report}"

    def repair_system(self, instruction):
        """High-level command to trigger self-improvement."""
        print(colored(f"🛠️ [AUTOPHAGY] Attempting System Repair: {instruction}", "magenta"))
        from core.evolution import EvolutionManager
        evolver = EvolutionManager(self.engine)
        return evolver.attempt_evolution(f"Basado en mis deficiencias actuales: {instruction}")
