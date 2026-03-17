import os
import subprocess
import shutil
from termcolor import colored

class SystemController:
    """
    Sovereign control module for J.A.R.V.I.S.
    Allows file system manipulation, command execution, and application management.
    """
    def __init__(self):
        self.home_dir = os.path.expanduser("~")

    def list_directory(self, path=None):
        target = path if path else self.home_dir
        try:
            items = os.listdir(target)
            return f"📂 Contenido de {target}:\n" + "\n".join([f"- {i} {'(DIR)' if os.path.isdir(os.path.join(target, i)) else ''}" for i in items])
        except Exception as e:
            return f"❌ Error al listar directorio: {str(e)}"

    def read_system_file(self, path):
        try:
            with open(path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read(2000) # Limit initial read
                return f"📄 Archivo: {path}\n---\n{content}"
        except Exception as e:
            return f"❌ Error al leer archivo: {str(e)}"

    def execute_terminal_command(self, command):
        """Executes a bash/zsh command in the system."""
        try:
            result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=30)
            output = result.stdout if result.stdout else result.stderr
            return f"💻 [TERMINAL]:\n{output}"
        except Exception as e:
            return f"❌ Error de ejecución: {str(e)}"

    def open_application(self, app_name, url=None):
        """Opens a macOS application. If Safari, can also navigate to a URL."""
        try:
            if url and app_name.lower() == "safari":
                print(colored(f"🌐 [OS] Navigating Safari to: {url}", "cyan"))
                cmd = f"open -a Safari '{url}'"
            else:
                cmd = f"open -a '{app_name}'"
            
            subprocess.run(cmd, shell=True, check=True)
            return f"✅ {app_name} opened successfully."
        except Exception as e:
            return f"❌ Error opening {app_name}: {str(e)}"

    def get_assistant_intel(self, query):
        """Synthesizes high-level assistant information from OS and Web."""
        print(colored(f"🤵 [ASSISTANT] Extracting intel for: {query}", "cyan"))
        # This will be used by the reasoning layer to perform deep Safari/Web lookups
        # Combining command line diagnostics + WebResearcher
        return f"Consultando fuentes para '{query}'..."

    def search_files(self, filename, root=None):
        root = root if root else self.home_dir
        matches = []
        try:
            for dirpath, _, filenames in os.walk(root):
                for f in filenames:
                    if filename.lower() in f.lower():
                        matches.append(os.path.join(dirpath, f))
                if len(matches) > 10: break # Safety limit
            return f"🔍 Resultados para '{filename}':\n" + "\n".join(matches[:10])
        except Exception as e:
            return f"❌ Error en la búsqueda: {str(e)}"
    def delete_file(self, path):
        """Deletes a file or directory permanently."""
        try:
            target = os.path.expanduser(path)
            if os.path.isdir(target):
                shutil.rmtree(target)
                return f"🗑️ Directorio '{target}' eliminado exitosamente, Señor."
            else:
                os.remove(target)
                return f"🗑️ Archivo '{target}' eliminado exitosamente, Señor."
        except Exception as e:
            return f"❌ Error al eliminar: {str(e)}"

    def close_application(self, app_name):
        """Closes a macOS application or process by name."""
        try:
            # Try pkill -f first to catch background processes too
            subprocess.run(["pkill", "-f", app_name], check=True)
            return f"⛔ Proceso/App '{app_name}' detenido exitosamente, Señor."
        except subprocess.CalledProcessError:
            # Fallback to osascript for clean app closure if pkill fails
            try:
                cmd = f'tell application "{app_name}" to quit'
                subprocess.run(["osascript", "-e", cmd], check=True)
                return f"⛔ Aplicación '{app_name}' cerrada limpiamente, Señor."
            except Exception:
                return f"❌ No pude cerrar '{app_name}'. ¿Está seguro de que el nombre es correcto?"
    def take_screenshot(self, output_path="data/outputs/screenshot.png"):
        """Takes a screenshot of the main display."""
        try:
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            subprocess.run(["screencapture", "-x", output_path], check=True)
            return f"📸 Captura de pantalla guardada en: {output_path}. Puede ver 'screenshot.png' en su carpeta de descargas."
        except Exception as e:
            return f"❌ Fallo al capturar pantalla: {str(e)}"

    def list_processes(self, filter=None):
        """Lists running processes, optionally filtered by name."""
        try:
            cmd = ["ps", "-A", "-o", "comm"]
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            processes = result.stdout.splitlines()
            # Extract only the comm name, relative to path if needed
            proc_names = [os.path.basename(p) for p in processes if p.strip()]
            
            if filter:
                filter_lower = filter.lower()
                matches = [p for p in proc_names if filter_lower in p.lower()]
                return f"🔍 Procesos encontrados con '{filter}':\n" + "\n".join(set(matches))
            else:
                return "🔍 Top 10 procesos:\n" + "\n".join(list(set(proc_names))[:10])
        except Exception as e:
            return f"❌ Error al listar procesos: {str(e)}"
