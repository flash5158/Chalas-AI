import os
import shutil
import glob
from termcolor import colored

def run_janitor():
    print(colored("🧹 [JANITOR] Iniciando protocolo de optimización de almacenamiento...", "cyan", attrs=["bold"]))
    
    # 1. Root Clean (Deployment Scripts & Temp JSONs)
    root_purge_patterns = [
        "deploy_*.py", 
        "response*.json", 
        "debug_sd.py", 
        "test_gen_fix.py",
        "antigravity_patcher.py",
        "system_errors.log",
        "crash_log.txt",
        "alexandria.log",
        "*.log"
    ]
    
    print(colored("\n[1/5] Limpiando scripts de parche y archivos temporales del root...", "yellow"))
    for pattern in root_purge_patterns:
        for f in glob.glob(pattern):
            try:
                os.remove(f)
                print(f"   ✅ Eliminado: {f}")
            except Exception as e:
                print(f"   ❌ Error al eliminar {f}: {e}")

    # 2. Log Rotation (logs/ folder)
    print(colored("\n[2/5] Vaciando carpeta de logs...", "yellow"))
    if os.path.exists("logs"):
        for f in os.listdir("logs"):
            f_path = os.path.join("logs", f)
            try:
                if os.path.isfile(f_path): os.remove(f_path)
                elif os.path.islink(f_path): os.unlink(f_path)
                elif os.path.isdir(f_path): shutil.rmtree(f_path)
                print(f"   ✅ Log purgado: {f}")
            except Exception as e:
                print(f"   ❌ Error en logs/{f}: {e}")

    # 3. Data Cleanup (temp and old outputs)
    print(colored("\n[3/5] Limpiando data/temp y archivando outputs antiguos...", "yellow"))
    temp_dir = "data/temp"
    if os.path.exists(temp_dir):
        for f in os.listdir(temp_dir):
            try:
                os.remove(os.path.join(temp_dir, f))
                print(f"   ✅ Temp purgado: {f}")
            except Exception as e:
                print(f"   ❌ Error en {temp_dir}/{f}: {e}")

    # 4. Cache Purge (__pycache__, .DS_Store)
    print(colored("\n[4/5] Limpiando caches del sistema (__pycache__)...", "yellow"))
    for root, dirs, files in os.walk("."):
        for d in dirs:
            if d == "__pycache__":
                d_path = os.path.join(root, d)
                try:
                    shutil.rmtree(d_path)
                    print(f"   ✅ Cache eliminado: {d_path}")
                except: pass
        for f in files:
            if f == ".DS_Store":
                f_path = os.path.join(root, f)
                try:
                    os.remove(f_path)
                except: pass

    # 5. Backup Redundancy
    print(colored("\n[5/5] Analizando carpetas de backup redundantes...", "yellow"))
    backup_dirs = ["src_backup", "backups"]
    for b in backup_dirs:
        if os.path.exists(b):
            try:
                shutil.rmtree(b)
                print(colored(f"   ✅ Backup antiguo eliminado: {b}", "green"))
            except Exception as e:
                print(f"   ❌ Error al eliminar {b}: {e}")

    print(colored("\n✨ [JANITOR] Optimización completada. El sistema está más ligero, Señor.", "cyan", attrs=["bold"]))

if __name__ == "__main__":
    run_janitor()
