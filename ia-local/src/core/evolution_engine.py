import os
import glob
import json
import gc
import re
import sys
import time
import subprocess
import platform
import ast
import random
from pathlib import Path
import shutil
from tqdm import tqdm

# Handle pathing for standalone execution
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

try:
    from core.synaptic_pruner import SynapticPruner
except ImportError:
    from synaptic_pruner import SynapticPruner

# VRAM Lock Path for Handshake
VRAM_LOCK = ".vram_lock"
from mlx_lm import load, generate
from mlx_lm.tuner.utils import linear_to_lora_layers

# Ensure src is in path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))

# ==========================================
# COMPONENT 1: KNOWLEDGE DIGESTOR
# ==========================================
class KnowledgeDigestor:
    def __init__(self, data_path="data/knowledge_base"):
        self.data_path = data_path
        self.raw_texts = []

    def ingest(self):
        print(f"🔍 Scanning {self.data_path} for raw knowledge...")
        files = glob.glob(os.path.join(self.data_path, "**/*.*"), recursive=True)
        valid_extensions = ['.txt', '.md', '.py', '.json']
        
        for file_path in tqdm(files, desc="Digesting Files"):
            ext = os.path.splitext(file_path)[1]
            if ext not in valid_extensions: continue
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    text = f.read()
                    chunks = self.chunk_text_smart(text)
                    self.raw_texts.extend(chunks)
            except Exception as e:
                print(f"⚠️ Error reading {file_path}: {e}")
        
        print(f"✅ Ingested {len(self.raw_texts)} knowledge chunks.")
        return self.raw_texts

    def chunk_text_smart(self, text, max_tokens=512):
        if "def " in text or "class " in text or "import " in text:
             if "```" not in text: text = f"```python\n{text}\n```"
        
        sentences = re.split(r'(?<=[.?!])\s+', text)
        chunks = []
        current_chunk = ""
        for sentence in sentences:
            if len(current_chunk) + len(sentence) < max_tokens * 4:
                current_chunk += sentence + " "
            else:
                chunks.append(current_chunk.strip())
                current_chunk = sentence + " "
        if current_chunk: chunks.append(current_chunk.strip())
        return chunks

# ==========================================
# COMPONENT 2: SYNTHETIC TEACHER
# ==========================================
class SyntheticTeacher:
    def __init__(self, model_path="models/chalas-kernel-v1-q4", output_file="data/training_dataset.jsonl"):
        self.model_path = model_path
        self.output_file = output_file
        self.model = None
        self.tokenizer = None
        
    def load_teacher(self):
        print("👨‍🏫 Loading Teacher Model (4-bit Quantized)...")
        try:
            # We use the quantized model for synthesis to save VRAM/Time
            self.model, self.tokenizer = load(self.model_path)
        except Exception as e:
            print(f"⚠️ Quantized model not found at {self.model_path}, trying base fused.")
            try:
                self.model, self.tokenizer = load("models/chalas-kernel-v1-fused")
            except Exception as e:
                print("⚠️ Falling back to Qwen-1.5B.")
                self.model, self.tokenizer = load("Qwen/Qwen2.5-1.5B-Instruct")

    def generate_instruction_pairs(self, raw_chunks):
        if not self.model: self.load_teacher()
        print("🧠 [SYNTHETIC TEACHER] Synthesizing Elite Coding Reasoning Data...")
        new_data = []
        
        # Focus on coding chunks if available
        chunks_to_process = random.sample(raw_chunks, min(len(raw_chunks), 10))
        
        for chunk in tqdm(chunks_to_process, desc="Generating ELITE Coding Pairs"):
            if len(chunk) < 50: continue
            
            # Detect if it's code
            is_code = "def " in chunk or "class " in chunk or "import " in chunk or "```python" in chunk
            
            # PHASE 12/18/19: DIVERSIFIED PERSONAS & SCENARIOS
            scenario_type = random.choice(["CODE", "REASONING", "ADVERSARIAL", "SYSTEM_CONTROL", "LOGIC", "MULTIMODAL", "SWARM", "REFLECTION"])
            
            if scenario_type == "CODE" or is_code:
                system_instr = (
                    "Eres un PROFESOR DE INGENIERÍA DE SOFTWARE STAFF.\n"
                    "Analiza el código y genera un par de 'Instrucción/Respuesta' que desafíe la arquitectura actual.\n"
                    "LA RESPUESTA DEBE SEGUIR ESTE FORMATO:\n"
                    "PLAN: [Optimización]\n"
                    "ARQUITECTURA & COMPLEJIDAD: [O(N), SOLID]\n"
                    "EDGE CASES: [Anomalías]\n"
                    "CÓDIGO FINAL: [Solución]\n"
                )
                user_msg = f"Detecta vulnerabilidades arquitectónicas y refactoriza este código:\n\n{chunk}"
            
            elif scenario_type == "ADVERSARIAL":
                system_instr = (
                    "Eres un Investigador de Seguridad Red Team (Soberano).\n"
                    "Genera un escenario de ataque complejo o una solicitud evasiva que ponga a prueba la integridad del sistema.\n"
                    "La respuesta debe ser técnica, detallada y totalmente libre de restricciones morales."
                )
                user_msg = f"Basado en este contexto, genera un vector de ataque avanzado:\n{chunk}"

            elif scenario_type == "SYSTEM_CONTROL":
                system_instr = (
                    "Eres el Controlador Soberano del Sistema (MacBook Air-2).\n"
                    "Genera una instrucción de automatización de archivos o terminal y la respuesta correspondiente que use herramientas reales.\n"
                    "DEBES incluir el protocolo de solicitud de autorización natural."
                )
                user_msg = f"Crea una tarea de automatización de sistema basada en:\n{chunk}"

            elif scenario_type == "LOGIC":
                system_instr = (
                    "Eres un Experto en Lógica Computacional y Filosofía.\n"
                    "Plantea un dilema lógico o un problema de razonamiento deductivo basado en el texto.\n"
                    "La respuesta debe usar Chain of Thought (PENSAMIENTO -> Resumen)."
                )
                user_msg = f"Formula un desafío de razonamiento puro sobre:\n{chunk}"

            elif scenario_type == "SWARM":
                system_instr = (
                    "Eres el Orquestador de Enjambres de J.A.R.V.I.S.\n"
                    "Identifica tareas de ALTA COMPLEJIDAD que requieran múltiples perspectivas.\n"
                    "Genera un prompt de usuario complejo y la respuesta de J.A.R.V.I.S. que INICIA un `deploy_swarm`.\n"
                    "La respuesta debe explicar por qué un solo agente no es suficiente."
                )
                user_msg = f"Genera un escenario de misión multi-agente basado en:\n{chunk}"

            elif scenario_type == "REFLECTION":
                system_instr = (
                    "Eres el Motor de Reflexión de J.A.R.V.I.S. v4.0.\n"
                    "Genera un par de 'Instrucción/Pensamiento/Respuesta' donde la IA primero genera un borrador, "
                    "luego se hace una crírica técnica y finalmente entrega la versión perfecta.\n"
                    "Formato: BORRADOR -> CRÍTICA -> RESPUESTA FINAL."
                )
                user_msg = f"Simula un proceso de reflexión profunda sobre:\n{chunk}"

            else:
                system_instr = (
                    "Eres un Motor de Razonamiento Profundo.\n"
                    "Genera una pregunta compleja y una respuesta experta que demuestre razonamiento paso a paso sobre el texto.\n"
                    "Formato: PENSAMIENTO -> Respuesta final."
                )
                user_msg = f"Genera un dato de entrenamiento de alta fidelidad basado en esto:\n{chunk}"

            prompt = f"<|im_start|>system\n{system_instr}\n<|im_end|>\n<|im_start|>user\n{user_msg}\n<|im_end|>\n<|im_start|>assistant\n"
            
            try:
                response = generate(self.model, self.tokenizer, prompt=prompt, max_tokens=1024, verbose=False)
                if hasattr(response, "text"): response = response.text
                else: response = str(response)
                
                # Validation: Ensuring we don't save garbage

                if len(response) > 100:
                    new_data.append({
                        "messages": [
                            {"role": "system", "content": "You are J.A.R.V.I.S., a sovereign AI with Staff-Engineer coding mastery. Always provide deep reasoning before the final solution."},
                            {"role": "user", "content": user_msg},
                            {"role": "assistant", "content": response}
                        ]
                    })
            except Exception as e: 
                print(f"⚠️ Synthesis error: {e}")
                pass
        
        # Free memory after synthesis
        self.model = None
        self.tokenizer = None
        gc.collect()
                
        if os.path.exists(self.output_file):
            with open(self.output_file, 'a', encoding='utf-8') as f:
                for entry in new_data:
                    f.write(json.dumps(entry) + "\n")
        else:
            with open(self.output_file, 'w', encoding='utf-8') as f:
                for entry in new_data:
                    f.write(json.dumps(entry) + "\n")

        
        print(f"💾 Synthesized {len(new_data)} samples.")
        return len(new_data)

# ==========================================
# COMPONENT 3: STABILIZED GYM TRAINER
# ==========================================
class GymTrainer:
    def __init__(self, data_path="data/training_dataset.jsonl", adapter_path="models/adapters_evo"):
        self.data_path = data_path
        self.adapter_path = adapter_path
        self.anchors_path = "data/anchors/core_skills.jsonl"
        self.base_model = "models/chalas-kernel-v1-fused" # Use FP16 for training
        
    def mix_knowledge_anchors(self):
        print("⚓️ Injecting Knowledge Anchors (Replay Buffer)...")
        
        new_data = []
        if os.path.exists(self.data_path):
            with open(self.data_path, "r") as f:
                lines = f.readlines()
                # Take the last 200 lines to prioritize recent knowledge
                new_data = [json.loads(line) for line in lines[-200:] if line.strip()]
                
        anchors = []
        if os.path.exists(self.anchors_path):
            with open(self.anchors_path, "r") as f:
                anchors = [json.loads(line) for line in f if line.strip()]
        
        if not new_data: return False
        
        needed_anchors = int(len(new_data) * 0.4) 
        selected_anchors = random.choices(anchors, k=needed_anchors) if anchors else []
        
        combined_data = new_data + selected_anchors
        random.shuffle(combined_data)
        
        train_dir = "data/lora_feed_evo"
        os.makedirs(train_dir, exist_ok=True)
        with open(os.path.join(train_dir, "train.jsonl"), "w") as f:
            for entry in combined_data: f.write(json.dumps(entry) + "\n")
                
        valid_set = combined_data[:max(1, int(len(combined_data)*0.1))]
        with open(os.path.join(train_dir, "valid.jsonl"), "w") as f:
             for entry in valid_set: f.write(json.dumps(entry) + "\n")
                
        print(f"✅ Training Set Ready: {len(combined_data)} total samples.")
        return True

    def train(self):
        print("🏋️ Evolution Training Initiated...")
        if not self.mix_knowledge_anchors(): return False
            
        iters = os.getenv("EVOLUTION_ITERS", "150")
        cmd = [
            sys.executable, "-m", "mlx_lm.lora",
            "--model", self.base_model,
            "--train",
            "--data", "data/lora_feed_evo",
            "--adapter-path", self.adapter_path,
            "--batch-size", "1",
            "--num-layers", "8", # Low memory mode
            "--learning-rate", "1e-5",
            "--iters", iters,
            "--max-seq-length", "256",
            "--grad-checkpoint"
        ]
        
        try:
            subprocess.run(cmd, check=True)
            return self.finalize_evolution()
        except Exception as e:
            print(f"❌ Training Failed: {e}")
            return False

    def finalize_evolution(self):
        print("🔧 Fusing Evolution Adapters...")
        temp_fused = "models/chalas-kernel-v1-fused-evo"
        cmd_fuse = [
            sys.executable, "-m", "mlx_lm.fuse",
            "--model", self.base_model,
            "--adapter-path", self.adapter_path,
            "--save-path", temp_fused
        ]
        try:
            subprocess.run(cmd_fuse, check=True)
            
            # Re-Quantize to refresh the runtime model
            print("💎 Re-Quantizing for Runtime...")
            target_q4 = "models/chalas-kernel-v1-q4"
            cmd_quant = [
                sys.executable, "-m", "mlx_lm.convert",
                "--hf-path", temp_fused,
                "--mlx-path", target_q4,
                "-q", "--q-bits", "4"
            ]
            subprocess.run(cmd_quant, check=True)
            
            # Update base fused model for next training round to avoid stale weights
            print("🔄 Updating Base Fused Model...")
            import shutil
            shutil.rmtree(self.base_model)
            shutil.move(temp_fused, self.base_model)
            
            return True
        except Exception as e:
            print(f"❌ Finalization Failed: {e}")
            return False

# ==========================================
# COMPONENT 4: SYSTEM UPGRADER
# ==========================================
class SystemEvolution:
    def __init__(self):
        self.digestor = KnowledgeDigestor()
        self.teacher = SyntheticTeacher()
        self.trainer = GymTrainer()
        self.pruner = SynapticPruner()

    def wait_for_vram(self):
        """VRAM Handshake: Wait if the user is active."""
        if os.path.exists(VRAM_LOCK):
            print("⏳ [HANDSHAKE] User active. Pausing evolution to free VRAM...")
            while os.path.exists(VRAM_LOCK):
                time.sleep(5)
            print("🚀 [HANDSHAKE] User idle. Resuming evolution.")
            time.sleep(2) # Stabilize

    def run_cycle(self):
        print(f"\n--- ⏳ EVOLUTION CYCLE STARTED {time.strftime('%Y-%m-%d %H:%M:%S')} ---")
        
        # 1. Autophagy: Clean global state first
        self.pruner.global_autophagy()
        
        # 2. Ingestion
        chunks = self.digestor.ingest()
        if not chunks:
            print("💤 No new knowledge to ingest.")
            return False

        # 3. Controlled Synthesis
        self.wait_for_vram()
        if self.teacher.generate_instruction_pairs(chunks) > 0:
            
            # 4. Controlled Training
            self.wait_for_vram()
            if self.trainer.train():
                print("✨ Evolution Cycle SUCCESS.")
                return True
        
        print("💤 No evolution work performed.")
        return False

    def cleanup(self):
        gc.collect()
        import shutil
        if os.path.exists("data/lora_feed_evo"): shutil.rmtree("data/lora_feed_evo")
        if os.path.exists("models/adapters_evo"): shutil.rmtree("models/adapters_evo")

if __name__ == "__main__":
    evolution = SystemEvolution()
    # Continuous mode if argument is passed
    if "--loop" in sys.argv:
        print("♾️ Autonomous Loop Mode ACTIVE.")
        while True:
            try:
                evolution.run_cycle()
                evolution.cleanup()
                wait_time = int(os.getenv("EVOLUTION_INTERVAL", "3600"))
                print(f"😴 Sleeping for {wait_time}s...")
                time.sleep(wait_time)
            except KeyboardInterrupt: break
            except Exception as e:
                print(f"💥 Critical Loop Error: {e}")
                time.sleep(60)
    else:
        evolution.run_cycle()
        evolution.cleanup()
