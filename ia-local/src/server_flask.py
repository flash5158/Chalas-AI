from flask import Flask, request, jsonify, Response, send_from_directory
from flask_cors import CORS
from core.engine import ChalasEngine
from core.memory_manager import SessionManager # [PHASE 2]
from core.autonomy import AntigravityEngine   # [PHASE 2]
from capabilities.document_generator import DocumentGenerator
from capabilities.doc_reader import DocumentReader
from capabilities.vision import VisionEye
import os
import json
import time
import gc

# --- Configuration ---
STATIC_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "interface/web")
OUTPUT_FOLDER = "data/outputs"

app = Flask(__name__, static_folder=STATIC_FOLDER, static_url_path="")
CORS(app)

# Initialize Kernel Global
print("Initializing Chalas AI for Web API...")
engine = ChalasEngine()
engine.boot()

# [PHASE 2] Initialize Managers
session_manager = SessionManager(max_sessions=50)
antigravity = AntigravityEngine(engine)

# Initialize Capabilities
doc_gen = DocumentGenerator(output_dir=OUTPUT_FOLDER)
doc_reader = DocumentReader()
vision = VisionEye()

# Ensure output folder exists
if not os.path.exists(OUTPUT_FOLDER):
    os.makedirs(OUTPUT_FOLDER)

@app.route("/")
def index():
    return send_from_directory(STATIC_FOLDER, "index.html")

@app.route("/<path:path>")
def static_files(path):
    response = send_from_directory(STATIC_FOLDER, path)
    response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
    return response

# Serve generated outputs (images, pdfs)
@app.route("/outputs/<path:filename>")
def serve_output(filename):
    return send_from_directory(os.path.abspath(OUTPUT_FOLDER), filename)


@app.route("/api/upload", methods=["POST"])
def upload_file():
    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400
    file = request.files['file']
    chat_id = request.form.get('chatId', 'default') # IMPORTANT: Get Chat ID
    
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400
    
    # Save temp
    temp_path = os.path.join("data/temp", file.filename)
    if not os.path.exists("data/temp"):
        os.makedirs("data/temp")
    file.save(temp_path)
    
    # Process
    try:
        if file.filename.lower().endswith(('.png', '.jpg', '.jpeg', '.webp')):
            description = vision.analyze_image(temp_path)
            # AGGRESSIVE UNLOAD to free memory for LLM
            vision.unload_model()
            
            # Inject vision result into memory
            session_manager.update_history(
                chat_id, 
                f"[System: User uploaded image {file.filename}]", 
                f"Vision Analysis: {description}"
            )
            return jsonify({"status": "success", "type": "image", "analysis": description})
        else:
            # READ FULL CONTENT (Now robustly cleaned)
            content = doc_reader.read_file(temp_path)
            
            # TOKEN SAFETY STRATEGY
            limit = 40000 
            truncated = len(content) > limit
            safe_content = content[:limit]
            
            if truncated:
                safe_content += "\n... [DOCUMENT TRUNCATED DUE TO LENGTH] ..."

            # INJECT INTO MEMORY WITH CLEAR DELIMITERS
            system_note = (
                f"[System: User uploaded document '{file.filename}'. Content follows:]\n"
                f"\"\"\"\n{safe_content}\n\"\"\"\n"
                f"[End of Document: '{file.filename}']"
            )
                
            session_manager.update_history(
                chat_id, 
                system_note, 
                f"I have read the document '{file.filename}'. It is loaded into my context. What would you like to know?"
            )
            
            return jsonify({
                "status": "success", 
                "type": "document", 
                "preview": content[:200] + "...", # Just for UI preview
                "truncated": truncated
            })
            
    except Exception as e:
        print(f"Upload Error: {e}")
        return jsonify({"error": str(e)}), 500

@app.route("/api/library", methods=["GET"])
def get_library():
    files = []
    # Scan outputs
    if os.path.exists(OUTPUT_FOLDER):
        for f in os.listdir(OUTPUT_FOLDER):
            if not f.startswith('.'):
                path = os.path.join(OUTPUT_FOLDER, f)
                files.append({
                    "name": f,
                    "type": "image" if f.endswith(('.png', '.jpg')) else "document",
                    "path": f"/outputs/{f}",
                    "date": os.path.getmtime(path)
                })
    # Sort by date desc
    files.sort(key=lambda x: x['date'], reverse=True)
    return jsonify({"files": files})

# --- Chat History API ---
CHATS_DIR = "data/chats"
if not os.path.exists(CHATS_DIR): os.makedirs(CHATS_DIR)

@app.route("/api/chats", methods=["GET"])
def list_chats():
    chats = []
    for f in os.listdir(CHATS_DIR):
        if f.endswith(".json"):
            try:
                path = os.path.join(CHATS_DIR, f)
                with open(path, 'r') as file:
                    data = json.load(file)
                    # Safe get
                    title = data.get("title", "New Chat")
                    last_msg = data.get("history", [])[-1]["assistant"] if data.get("history") else "Empty"
                    chats.append({
                        "id": f.replace(".json", ""),
                        "title": title,
                        "preview": last_msg[:50] + "...",
                        "date": os.path.getmtime(path)
                    })
            except Exception as e: pass
    chats.sort(key=lambda x: x['date'], reverse=True)
    return jsonify({"chats": chats})

@app.route("/api/chats/<chat_id>", methods=["GET"])
def get_chat(chat_id):
    path = os.path.join(CHATS_DIR, f"{chat_id}.json")
    if os.path.exists(path):
        with open(path, 'r') as f:
            return jsonify(json.load(f))
    return jsonify({"error": "Not found"}), 404

@app.route("/api/chats/<chat_id>", methods=["DELETE"])
def delete_chat(chat_id):
    try:
        print(f"Received DELETE request for chat: {chat_id}")
        path = os.path.join(CHATS_DIR, f"{chat_id}.json")
        if os.path.exists(path):
            os.remove(path)
            print(f"Successfully deleted chat: {chat_id}")
            return jsonify({"status": "success"})
        print(f"Chat not found: {chat_id}")
        return jsonify({"error": "Not found"}), 404
    except Exception as e:
        print(f"Error executing delete for {chat_id}: {e}")
        return jsonify({"error": str(e)}), 500

# --- Training API ---
@app.route("/api/training", methods=["GET"])
def get_training_logs():
    logs = []
    
    # 1. Autophagy Insights (The "Brain")
    insight_path = "data/knowledge/self_improvement.jsonl"
    if os.path.exists(insight_path):
        with open(insight_path, 'r') as f:
            for line in f:
                try:
                    entry = json.loads(line)
                    logs.append({
                        "type": "insight",
                        "timestamp": entry.get("timestamp", 0),
                        "source": "Chat Analysis",
                        "content": entry.get("insight", "Unknown insight")
                    })
                except Exception as e: pass

    # 2. Web Patches (The "Fixes")
    patch_path = "data/knowledge/patches_and_fixes.jsonl"
    if os.path.exists(patch_path):
        with open(patch_path, 'r') as f:
            for line in f:
                try:
                    entry = json.loads(line)
                    logs.append({
                        "type": "patch",
                        "timestamp": entry.get("timestamp", 0),
                        "source": "Autonomous Web Repair",
                        "content": f"Fixed defect: {entry.get('defect', '')[:50]}...",
                        "detail": entry.get("proposed_fix", "")
                    })
                except Exception as e: pass
                
    # Sort by newest first
    logs.sort(key=lambda x: x["timestamp"], reverse=True)
    return jsonify(logs)

@app.route("/api/sleep", methods=["POST"])
def toggle_sleep():
    data = request.json
    active = data.get("active", False)
    
    # Toggle Autophagy Sleep Mode
    autophagy.sleep_mode = active
    
    status = "activated" if active else "deactivated"
    print(f"🌙 Sleep Mode {status} via API.")
    
    # If activating, trigger a learning cycle immediately
    if active:
        # Run in background to not block request
        import threading
        def run_sleep_cycle():
            print("💤 Starting autonomous sleep cycle...")
            try:
                autophagy.learn_from_chat_history(session_manager.sessions)
                # Also process error logs if we had a method for it
                # For now, standard learning covers it if errors are in chat history
            except Exception as e:
                print(f"Sleep cycle error: {e}")
                
        threading.Thread(target=run_sleep_cycle).start()
    
    return jsonify({"status": "success", "sleep_mode": active})

# Updated Chat Endpoint for Persistence & Session Management
@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.json
    user_input = data.get("message", "")
    chat_id = data.get("chatId")
    
    if not chat_id:
        chat_id = session_manager.create_session()
        
    # Get History
    session = session_manager.get_session(chat_id)
    history = session["history"]
    
    response_text = ""
    start_time = time.time()
    intent_handled = False
    
    # HYPER-LEARNING: Inject Core Rules into Context
    # We fetch the consolidated rules and add them to the system prompt
    learned_rules = session_manager.get_learned_rules()
    system_prompt = "You are Chalas AI, a sovereign intelligence." # Base prompt
    
    if learned_rules:
        system_prompt += f"\n\n[AUTONOMOUSLY LEARNED RULES]:\n{learned_rules}"
        print(f"🧠 [HYPER-LEARNING] Injected {len(learned_rules)} bytes of knowledge.")

    try:
        lower_input = user_input.lower()

        # [PHASE 2] Antigravity Unsupervised Trigger
        if "antigravity start" in lower_input:
             # This blocks! In real world should cause async
             # antigravity.dream_cycle() # Legacy
             return jsonify({"response": "Antigravity Cycle Initiated. I am dreaming...", "time": 0.1})

        # helper to clean prompt
        def extract_prompt(text, triggers):
            for t in triggers:
                if t in text:
                    return text.split(t, 1)[1].strip()
            return text

        img_triggers = ["/imagine ", "create an image of ", "generate an image of ", "draw ", "crea una imagen de ", "genera una imagen de ", "dibuja ", "haz una imagen de "]
        pdf_triggers = ["/pdf ", "create a pdf of ", "genera un pdf de ", "haz un pdf de "]
        docx_triggers = ["/docx ", "create a doc of ", "genera un doc de ", "haz un word de "]

        intent_handled = False
        
        # 1. Image Generator Removed
        if any(lower_input.startswith(t) or t in lower_input for t in img_triggers if "/" in t) or \
           any(lower_input.startswith(t) for t in img_triggers if "/" not in t):
             response_text = "❌ Error: Note that image generation has been permanently disabled."
             intent_handled = True

        # 2. PDF
        elif any(lower_input.startswith(t) for t in pdf_triggers):
             content = extract_prompt(user_input, pdf_triggers)
             for t in pdf_triggers:
                if user_input.lower().startswith(t): content = user_input[len(t):].strip(); break
             result = doc_gen.generate_pdf(content)
             if "SUCCESS" in result:
                filename = result.split("saved to ")[-1].strip().split("/")[-1]
                response_text = f"📄 **PDF Created:** [Download {filename}](/outputs/{filename})"
             else: response_text = f"❌ Error: {result}"
             intent_handled = True
             
        # 3. DOCX
        elif any(lower_input.startswith(t) for t in docx_triggers):
             content = extract_prompt(user_input, docx_triggers)
             for t in docx_triggers:
                if user_input.lower().startswith(t): content = user_input[len(t):].strip(); break
             result = doc_gen.generate_docx(content)
             if "SUCCESS" in result:
                filename = result.split("saved to ")[-1].strip().split("/")[-1]
                response_text = f"📝 **Word Doc Created:** [Download {filename}](/outputs/{filename})"
             else: response_text = f"❌ Error: {result}"
             intent_handled = True

        if not intent_handled:
            # Normal Chat via Engine
            response_text = engine.think(user_input)
            
        # [PHASE 2] Update Session History
        session_manager.update_history(chat_id, user_input, response_text)
        
        # Also persist to disk for reload (legacy simple file persist)
        # We can eventually entrust SessionManager to load from disk too
        chat_path = os.path.join(CHATS_DIR, f"{chat_id}.json")
        title = "New Chat"
        if os.path.exists(chat_path):
             with open(chat_path, 'r') as f:
                 title = json.load(f).get("title", user_input[:30])
        elif len(history) == 1:
             title = user_input[:30]
             
        with open(chat_path, 'w') as f:
            json.dump({"id": chat_id, "title": title, "history": session_manager.get_history(chat_id)}, f)

    except Exception as e:
        response_text = f"⚠️ System Error: {str(e)}"
        print(f"Server Error: {e}") 
        
    return jsonify({
        "response": response_text,
        "time": round(time.time() - start_time, 2)
    })

from core.autophagy import Autophagy
import threading

# ... (Existing imports)

# Initialize Capabilities
doc_gen = DocumentGenerator(output_dir=OUTPUT_FOLDER)
doc_reader = DocumentReader()
vision = VisionEye()

# Initialize Autophagy (Sleep Mode)
autophagy = Autophagy(engine)

# ... (Existing code)

# --- Autophagy Control ---
@app.route("/api/sleep_mode", methods=["POST"])
def toggle_sleep_mode():
    data = request.json
    active = data.get("active", False)
    
    if active:
        if not autophagy.active:
            # Start in background thread so it doesn't block
            thread = threading.Thread(target=autophagy.sleep_mode_loop)
            thread.daemon = True
            thread.start()
            return jsonify({"status": "active", "message": "Autophagy started. Dreaming..."})
        else:
            return jsonify({"status": "active", "message": "Already dreaming."})
    else:
        autophagy.active = False
        return jsonify({"status": "inactive", "message": "Autophagy stopping..."})

@app.route("/api/sleep_status", methods=["GET"])
def get_sleep_status():
    # Return last dream/insight from knowledge file?
    try:
        if os.path.exists(autophagy.knowledge_path):
            with open(autophagy.knowledge_path, 'r') as f:
                lines = f.readlines()
                last_dream = json.loads(lines[-1]).get("insight", "No dreams yet.") if lines else "Void."
        else: last_dream = "No knowledge synthesized yet."
    except Exception as e: last_dream = "Error reading dream log."
    
    return jsonify({
        "active": autophagy.active,
        "last_dream": last_dream
    })

if __name__ == "__main__":
    print("CHALAS WEB INTERFACE ONLINE @ http://localhost:5000")
    # Enable Threading to prevent blocking
    app.run(host="0.0.0.0", port=5000, debug=False, threaded=True)
