import os
import subprocess
import sys
import re
from termcolor import colored

class AppForge:
    """
    J.A.R.V.I.S. AppForge: Autonomous Full-Stack Development Engine.
    Implements a recursive loop: Architect -> Coder -> QA (Tests) -> Executor -> Fixer.
    """
    def __init__(self, engine):
        self.engine = engine
        self.max_fixing_attempts = 3
        self.workspace = "data/appforge_workspace"
        os.makedirs(self.workspace, exist_ok=True)

    def create_autonomous_app(self, app_description):
        """
        The main entry point for end-to-end app creation.
        """
        print(colored(f"🚀 [APPFORGE] Initiating project: {app_description}", "cyan", attrs=["bold"]))
        
        # 1. PLAN & ARCHITECT
        print(colored("🏗️ [APPFORGE] Designing architecture...", "yellow"))
        architecture_prompt = (
            f"Diseña la arquitectura para la siguiente aplicación: {app_description}.\n"
            "Define los archivos necesarios y las dependencias.\n"
            "Responde con un reporte técnico breve."
        )
        architecture = self.engine.think(architecture_prompt)
        
        # 2. GENERATE CODE & TESTS
        # We use the Swarm to ensure multi-agent quality
        print(colored("💻 [APPFORGE] Generating source code and unit tests...", "yellow"))
        mission = (
            f"Desarrolla la aplicación completa: {app_description}.\n"
            "Debes crear:\n"
            "1. El archivo principal de la app (app.py).\n"
            "2. Un archivo de tests unitarios (test_app.py) usando 'unittest' o 'pytest'.\n"
            "Usa la herramienta write_file para guardar cada archivo en data/appforge_workspace/."
        )
        swarm_result = self.engine.swarm.execute_mission(mission, roles=['architect', 'coder'])
        
        # 3. VERIFICATION LOOP (The 'Fix-Loop')
        return self._run_verification_loop(app_description)

    def _run_verification_loop(self, app_description):
        """Runs tests and fixes errors in a loop until success or max attempts."""
        for attempt in range(1, self.max_fixing_attempts + 1):
            print(colored(f"🔍 [APPFORGE] Verification Attempt {attempt}/{self.max_fixing_attempts}...", "blue"))
            
            # Execute tests
            test_output = self._execute_tests()
            
            if "[SUCCESS]" in test_output:
                print(colored(f"✅ [APPFORGE] Project validated successfully!", "green", attrs=["bold"]))
                return f"✅ Aplicación terminada y verificada con éxito.\n{test_output}"
            
            # If failed, trigger the 'Fixer' agent
            print(colored(f"❌ [APPFORGE] Tests failed. Analyzing and fixing...", "red"))
            fix_mission = (
                f"La aplicación '{app_description}' tiene errores en los tests.\n"
                f"ERRORES:\n{test_output}\n\n"
                "Analiza el código en data/appforge_workspace/ y los errores.\n"
                "Corrige el código y vuelve a escribir los archivos necesarios usando write_file."
            )
            self.engine.swarm.execute_mission(fix_mission, roles=['coder', 'security'])
            
        return f"⚠️ AppForge completó {self.max_fixing_attempts} intentos pero persisten errores. Reporte:\n{test_output}"

    def _execute_tests(self):
        """Runs the generated tests in a subprocess."""
        test_file = os.path.join(self.workspace, "test_app.py")
        if not os.path.exists(test_file):
            return "❌ Error: No se encontró el archivo de tests (test_app.py)."
        
        try:
            # Use specific python from venv if possible
            venv_python = os.path.join(os.getcwd(), "venv/bin/python3")
            python_exe = venv_python if os.path.exists(venv_python) else sys.executable
            
            # Add workspace to PYTHONPATH
            env = os.environ.copy()
            env["PYTHONPATH"] = f"{self.workspace}:{env.get('PYTHONPATH', '')}"
            
            result = subprocess.run(
                [python_exe, "-m", "unittest", "test_app.py"], # Run from inside or point accurately
                cwd=self.workspace,
                capture_output=True,
                text=True,
                env=env,
                timeout=30
            )
            
            full_out = result.stdout + result.stderr
            if result.returncode == 0:
                return f"[SUCCESS] Todos los tests pasaron.\n{full_out}"
            else:
                return f"[FAILURE] Errores encontrados:\n{full_out}"
                
        except Exception as e:
            return f"❌ Error ejecutando el subsistema de tests: {str(e)}"
