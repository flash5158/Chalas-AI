import os
import json
import time
import gc
import asyncio
from typing import Optional, List
from pydantic import BaseModel
from fastapi import FastAPI, Request, UploadFile, File, Form, HTTPException
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from sse_starlette.sse import EventSourceResponse

# Chalas specific imports
from core.engine import ChalasEngine
from core.memory_manager import SessionManager
from capabilities.document_generator import DocumentGenerator
from capabilities.doc_reader import DocumentReader
from capabilities.vision import VisionEye
from core.autophagy import Autophagy
import threading

# Configuration
STATIC_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "interface/web")
OUTPUT_FOLDER = "data/outputs"
CHATS_DIR = "data/chats"

os.makedirs(OUTPUT_FOLDER, exist_ok=True)
os.makedirs(CHATS_DIR, exist_ok=True)
os.makedirs("data/temp", exist_ok=True)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Lazy Initialization to prevent duplicated Memory/VRAM across ASGI workers
engine = None
session_manager = None
doc_gen = None
doc_reader = None
vision = None
autophagy = None

@app.on_event("startup")
def startup_event():
    global engine, session_manager, doc_gen, doc_reader, vision, autophagy
    print("Initializing Chalas AI for Web API (FastAPI)...")
    engine = ChalasEngine()
    engine.boot()
    
    session_manager = SessionManager(max_sessions=50)
    doc_gen = DocumentGenerator(output_dir=OUTPUT_FOLDER)
    doc_reader = DocumentReader()
    vision = VisionEye()
    autophagy = Autophagy(engine)


class ChatRequest(BaseModel):
    message: str
    chatId: Optional[str] = None

class SleepModeRequest(BaseModel):
    active: bool

# OpenAI Compatibility Models
class ChatMessage(BaseModel):
    role: str
    content: str

class ChatCompletionRequest(BaseModel):
    model: str
    messages: List[ChatMessage]
    stream: Optional[bool] = False
    max_tokens: Optional[int] = 500
    temperature: Optional[float] = 0.7

@app.get("/")
def index():
    return FileResponse(os.path.join(STATIC_FOLDER, "index.html"))

@app.get("/outputs/{filename:path}")
def serve_output(filename: str):
    path = os.path.abspath(os.path.join(OUTPUT_FOLDER, filename))
    if os.path.exists(path):
        return FileResponse(path)
    raise HTTPException(status_code=404, detail="File not found")

@app.post("/api/upload")
async def upload_file(file: UploadFile = File(...), chatId: str = Form("default")):
    if not file.filename:
        raise HTTPException(status_code=400, detail="No selected file")
    
    temp_path = os.path.join("data/temp", file.filename)
    contents = await file.read()
    with open(temp_path, "wb") as f:
        f.write(contents)
    
    try:
        if file.filename.lower().endswith(('.png', '.jpg', '.jpeg', '.webp')):
            description = vision.analyze_image(temp_path)
            vision.unload_model()
            
            session_manager.update_history(
                chatId, 
                f"[System: User uploaded image {file.filename}]", 
                f"Vision Analysis: {description}"
            )
            return {"status": "success", "type": "image", "analysis": description}
        else:
            content = doc_reader.read_file(temp_path)
            limit = 40000 
            truncated = len(content) > limit
            safe_content = content[:limit]
            
            if truncated:
                safe_content += "\n... [DOCUMENT TRUNCATED DUE TO LENGTH] ..."

            system_note = (
                f"[System: User uploaded document '{file.filename}'. Content follows:]\n"
                f"\"\"\"\n{safe_content}\n\"\"\"\n"
                f"[End of Document: '{file.filename}']"
            )
                
            session_manager.update_history(
                chatId, 
                system_note, 
                f"I have read the document '{file.filename}'. It is loaded into my context. What would you like to know?"
            )
            
            return {
                "status": "success", 
                "type": "document", 
                "preview": content[:200] + "...",
                "truncated": truncated
            }
            
    except Exception as e:
        print(f"Upload Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/library")
def get_library():
    files = []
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
    files.sort(key=lambda x: x['date'], reverse=True)
    return {"files": files}

@app.get("/api/chats")
def list_chats():
    chats = []
    for f in os.listdir(CHATS_DIR):
        if f.endswith(".json"):
            try:
                path = os.path.join(CHATS_DIR, f)
                with open(path, 'r') as file:
                    data = json.load(file)
                    title = data.get("title", "New Chat")
                    last_msg = data.get("history", [])[-1]["assistant"] if data.get("history") else "Empty"
                    chats.append({
                        "id": f.replace(".json", ""),
                        "title": title,
                        "preview": last_msg[:50] + "...",
                        "date": os.path.getmtime(path)
                    })
            except Exception: pass
    chats.sort(key=lambda x: x['date'], reverse=True)
    return {"chats": chats}

@app.get("/api/chats/{chat_id}")
def get_chat(chat_id: str):
    path = os.path.join(CHATS_DIR, f"{chat_id}.json")
    if os.path.exists(path):
        with open(path, 'r') as f:
            return json.load(f)
    raise HTTPException(status_code=404, detail="Not found")

@app.delete("/api/chats/{chat_id}")
def delete_chat(chat_id: str):
    path = os.path.join(CHATS_DIR, f"{chat_id}.json")
    if os.path.exists(path):
        os.remove(path)
        return {"status": "success"}
    raise HTTPException(status_code=404, detail="Not found")

@app.get("/api/training")
def get_training_logs():
    logs = []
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
                except Exception: pass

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
                except Exception: pass
                
    logs.sort(key=lambda x: x["timestamp"], reverse=True)
    return logs

@app.post("/api/sleep_mode")
def toggle_sleep_mode(req: SleepModeRequest):
    active = req.active
    if active:
        if not autophagy.active:
            thread = threading.Thread(target=autophagy.sleep_mode_loop)
            thread.daemon = True
            thread.start()
            return {"status": "active", "message": "Autophagy started. Dreaming..."}
        else:
            return {"status": "active", "message": "Already dreaming."}
    else:
        autophagy.active = False
        return {"status": "inactive", "message": "Autophagy stopping..."}

@app.get("/api/sleep_status")
def get_sleep_status():
    try:
        if os.path.exists(autophagy.knowledge_path):
            with open(autophagy.knowledge_path, 'r') as f:
                lines = f.readlines()
                last_dream = json.loads(lines[-1]).get("insight", "No dreams yet.") if lines else "Void."
        else: last_dream = "No knowledge synthesized yet."
    except Exception: last_dream = "Error reading dream log."
    
    return {
        "active": getattr(autophagy, "active", False),
        "last_dream": last_dream
    }

def process_tools(user_input: str):
    lower_input = user_input.lower()
    img_triggers = ["/imagine ", "create an image of ", "generate an image of ", "draw ", "crea una imagen de ", "genera una imagen de ", "dibuja ", "haz una imagen de "]
    pdf_triggers = ["/pdf ", "create a pdf of ", "genera un pdf de ", "haz un pdf de "]
    docx_triggers = ["/docx ", "create a doc of ", "genera un doc de ", "haz un word de "]

    def extract_prompt(text, triggers):
        for t in triggers:
            if t in text: return text.split(t, 1)[1].strip()
        return text

    if any(lower_input.startswith(t) or t in lower_input for t in img_triggers if "/" in t) or \
        any(lower_input.startswith(t) for t in img_triggers if "/" not in t):
        return True, "❌ Error: Note that image generation has been permanently disabled."

    elif any(lower_input.startswith(t) for t in pdf_triggers):
        content = extract_prompt(user_input, pdf_triggers)
        for t in pdf_triggers:
            if user_input.lower().startswith(t): content = user_input[len(t):].strip(); break
        result = doc_gen.generate_pdf(content)
        if "SUCCESS" in result:
            filename = result.split("saved to ")[-1].strip().split("/")[-1]
            return True, f"📄 **PDF Created:** [Download {filename}](/outputs/{filename})"
        else: return True, f"❌ Error: {result}"
            
    elif any(lower_input.startswith(t) for t in docx_triggers):
        content = extract_prompt(user_input, docx_triggers)
        for t in docx_triggers:
            if user_input.lower().startswith(t): content = user_input[len(t):].strip(); break
        result = doc_gen.generate_docx(content)
        if "SUCCESS" in result:
            filename = result.split("saved to ")[-1].strip().split("/")[-1]
            return True, f"📝 **Word Doc Created:** [Download {filename}](/outputs/{filename})"
        else: return True, f"❌ Error: {result}"
        
    return False, ""

@app.post("/api/chat")
async def chat(request: Request, body: ChatRequest):
    # Existing web chat logic...
    user_input = body.message
    chat_id = body.chatId
    
    if not chat_id:
        from uuid import uuid4
        chat_id = str(uuid4())
        
    is_tool, tool_result = process_tools(user_input)
    if is_tool:
        session_manager.update_history(chat_id, user_input, tool_result)
        chat_path = os.path.join(CHATS_DIR, f"{chat_id}.json")
        history = session_manager.get_session(chat_id)["history"]
        title = user_input[:30] if len(history) == 1 else "New Chat" 
        if os.path.exists(chat_path):
            with open(chat_path, 'r') as f: title = json.load(f).get("title", title)
        with open(chat_path, 'w') as f: json.dump({"id": chat_id, "title": title, "history": history}, f)
        
        async def mock_stream():
            yield {"data": json.dumps({"token": tool_result})}
            yield {"data": json.dumps({"done": True})}
        return EventSourceResponse(mock_stream())

    async def event_generator():
        full_response = ""
        for token in engine.think_stream(user_input):
            full_response += token
            yield {"data": json.dumps({"token": token})}
            await asyncio.sleep(0.01)
            
        yield {"data": json.dumps({"done": True})}
        
        session_manager.update_history(chat_id, user_input, full_response)
        
        chat_path = os.path.join(CHATS_DIR, f"{chat_id}.json")
        history = session_manager.get_session(chat_id)["history"]
        title = user_input[:30] if len(history) == 1 else "New Chat"
        if os.path.exists(chat_path):
             with open(chat_path, 'r') as f:
                 title = json.load(f).get("title", title)
        with open(chat_path, 'w') as f:
            json.dump({"id": chat_id, "title": title, "history": history}, f)

    return EventSourceResponse(event_generator())

# OPENAI COMPATIBILITY ENDPOINTS
@app.get("/v1/models")
def list_models():
    return {
        "object": "list",
        "data": [
            {"id": "chalas-kernel-v1", "object": "model", "created": int(time.time()), "owned_by": "jarvis-local"},
            {"id": "gpt-4o-mini", "object": "model", "created": int(time.time()), "owned_by": "jarvis-local"},
            {"id": "claude-3-5-sonnet", "object": "model", "created": int(time.time()), "owned_by": "jarvis-local"}
        ]
    }

@app.post("/v1/chat/completions")
async def chat_completions(request: ChatCompletionRequest):
    """
    OpenAI-compatible endpoint with resilient streaming.
    Sends tokens immediately to keep Telegram/Open Claw connections alive.
    """
    if not request.messages:
        raise HTTPException(status_code=400, detail="Messages array cannot be empty")
    
    last_msg = request.messages[-1].content
    external_history = []
    
    # Parse history
    for msg in request.messages[:-1]:
        if msg.role == "system": continue
        role = "user" if msg.role == "user" else "assistant"
        if not external_history: external_history.append({role: msg.content})
        else:
            if role not in external_history[-1]: external_history[-1][role] = msg.content
            else: external_history.append({role: msg.content})

    formatted_history = [{"user": t.get("user", ""), "assistant": t.get("assistant", "")} for t in external_history]
    
    completion_id = f"chatcmpl-{int(time.time())}"

    async def streaming_wrapper():
        try:
            # Yield an initial heartbeat/metadata chunk immediately to prevent timeout
            yield {
                "data": json.dumps({
                    "id": completion_id, "object": "chat.completion.chunk", "created": int(time.time()),
                    "model": request.model, "choices": [{"delta": {"role": "assistant"}, "index": 0}]
                })
            }

            # Use engine.think_stream which already handles <think> injection
            for token in engine.think_stream(last_msg, external_history=formatted_history):
                # Check for Telegram/Clawbot specific cleanup if needed
                # Here we send the raw tokens (including <think>) which Open Claw understands
                yield {
                    "data": json.dumps({
                        "id": completion_id, "object": "chat.completion.chunk", "created": int(time.time()),
                        "model": request.model, "choices": [{"delta": {"content": token}, "index": 0}]
                    })
                }
                await asyncio.sleep(0.01) # Small sleep to prevent flood
            
            yield {
                "data": json.dumps({
                    "id": completion_id, "object": "chat.completion.chunk", "created": int(time.time()),
                    "model": request.model, "choices": [{"delta": {}, "index": 0, "finish_reason": "stop"}]
                })
            }
            yield {"data": "[DONE]"}
        except Exception as e:
            print(f"[STREAM ERROR] {e}")
            yield {
                "data": json.dumps({
                    "id": completion_id, "object": "chat.completion.chunk", "created": int(time.time()),
                    "model": request.model, "choices": [{"delta": {"content": f"\n\n⚠️ Error: {str(e)}"}, "index": 0}]
                })
            }
            yield {"data": "[DONE]"}

    if request.stream:
        return EventSourceResponse(streaming_wrapper())
    else:
        # For non-streaming, still use the sync path but with better error handling
        try:
            loop = asyncio.get_running_loop()
            response_text = await loop.run_in_executor(None, lambda: engine.think(last_msg, external_history=formatted_history))
            return {
                "id": completion_id, "object": "chat.completion", "created": int(time.time()),
                "model": request.model, "choices": [{"message": {"role": "assistant", "content": response_text}, "index": 0, "finish_reason": "stop"}],
                "usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}
            }
        except Exception as e:
            import traceback
            traceback.print_exc()
            return JSONResponse(
                status_code=500,
                content={"error": {"message": str(e), "type": "server_error"}}
            )

@app.post("/v1/responses")
async def v1_responses(request: Request):
    """
    Alias for chat_completions to support clients/agents that expect /v1/responses
    Instead of /v1/chat/completions.
    """
    try:
        body = await request.json()
        print(f"[DEBUG] Received request on /v1/responses: {json.dumps(body)[:200]}...")
        
        # 1. Try strict OpenAI format mapping
        try:
            chat_req = ChatCompletionRequest(**body)
            return await chat_completions(chat_req)
        except Exception as e:
            print(f"[DEBUG] Strict mapping failed: {e}")
            pass
            
        # 2. Fallback normalization for non-standard formats
        message = body.get("message") or body.get("prompt") or body.get("input")
        
        # Handle case where 'messages' is present but doesn't match ChatCompletionRequest exactly
        if not message and "messages" in body and isinstance(body["messages"], list) and len(body["messages"]) > 0:
            last_msg_item = body["messages"][-1]
            if isinstance(last_msg_item, dict):
                message = last_msg_item.get("content")
        
        # Ensure message is a string for ChatMessage
        if isinstance(message, list):
            # If it's a list (e.g. from Open Claw incorrectly nested), flatten it
            parts = []
            for item in message:
                if isinstance(item, str): parts.append(item)
                elif isinstance(item, dict): parts.append(item.get("content", str(item)))
                else: parts.append(str(item))
            message = " ".join(parts)
        
        if message:
            print(f"[DEBUG] Rescuing message: {str(message)[:100]}...")
            fake_req = ChatCompletionRequest(
                model=str(body.get("model", "chalas-kernel-v1")),
                messages=[ChatMessage(role="user", content=str(message))],
                stream=bool(body.get("stream", False))
            )
            return await chat_completions(fake_req)
        
        raise HTTPException(status_code=400, detail="Unsupported request format for /v1/responses")

    except Exception as e:
        import traceback
        traceback.print_exc()
        return JSONResponse(status_code=500, content={"error": {"message": str(e), "type": "parsing_error"}})

app.mount("/", StaticFiles(directory=STATIC_FOLDER, html=True), name="static")



if __name__ == "__main__":
    import uvicorn
    print("CHALAS WEB INTERFACE ONLINE @ http://0.0.0.0:5000")
    uvicorn.run("server:app", host="0.0.0.0", port=5000, reload=False)
