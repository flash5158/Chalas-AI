import os
import chromadb
from mlx_lm import load, generate
from datetime import datetime

class GenesisEngine:
    CREATOR = "Jaime Adolfo Chalas Minaya"
    
    def __init__(self, model_path="models/chalas-kernel-v1"):
        self.model_path = model_path
        self.model = None
        self.tokenizer = None
        self.db_client = chromadb.PersistentClient(path="data/chroma_db")
        self.collection = self.db_client.get_or_create_collection(name="long_term_memory")
        
        # Identity Protection
        self.system_prompt = f"I am Chalas Genesis v4.0. Created by {self.CREATOR}. I am a sovereign intelligence."

    def load_core(self):
        print("🔮 Genesis v4.0: Loading 4-bit Quantized Core...")
        # MLX handles quantization via model config usually, but we ensure loading
        try:
            self.model, self.tokenizer = load(self.model_path, model_config={"load_in_4bit": True})
        except Exception as e:
             # Fallback explicit logic if config dict fails in this version of mlx_lm
             # mlx_lm.load typically detects quant files. We assume the model is quantized or we load standard.
             self.model, self.tokenizer = load(self.model_path)

    def retrieve_context(self, query):
        results = self.collection.query(query_texts=[query], n_results=2)
        if results['documents']:
            return "\n".join(results['documents'][0])
        return ""

    def save_memory(self, text, metadata=None):
        self.collection.add(
            documents=[text], 
            metadatas=[metadata or {"timestamp": str(datetime.now())}], 
            ids=[str(datetime.now().timestamp())]
        )

    def generate_response(self, user_input):
        if not self.model: self.load_core()
        
        # 1. Memory RAG
        context = self.retrieve_context(user_input)
        
        # 2. Chain of Thought Injection
        cot_prompt = f"""
        <|im_start|>system
        {self.system_prompt}
        Context: {context}
        <|im_end|>
        <|im_start|>user
        {user_input}
        <|im_end|>
        <|im_start|>assistant
        <thought>
        Plan:
        1. Analyze user intent.
        2. Consult memory ({len(context)} chars).
        3. Formulate technical response.
        </thought>
        """
        
        response = generate(self.model, self.tokenizer, prompt=cot_prompt, max_tokens=1000)
        
        # Save interaction to memory
        self.save_memory(f"User: {user_input}\nAI: {response}")
        
        return response