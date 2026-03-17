import json
import os
from datetime import datetime
from mlx_lm import load, generate

class TuringJudge:
    def __init__(self, model_path="models/chalas-kernel-v1", log_path="logs/daily_chat.json"):
        self.model_path = model_path
        self.log_path = log_path
        self.output_dataset = "data/training/turing_dataset.jsonl"
        self.model = None
        self.tokenizer = None

    def load_model(self):
        print("⚖️ Loading Turing Judge (LLM)...")
        try:
            self.model, self.tokenizer = load(self.model_path)
        except Exception as e:
            print("⚠️ Custom kernel not found, using base model.")
            self.model, self.tokenizer = load("Qwen/Qwen2.5-1.5B-Instruct")

    def evaluate_logs(self):
        if not os.path.exists(self.log_path):
            print("⚠️ No logs found for evaluation.")
            return

        if not self.model: self.load_model()
        
        with open(self.log_path, 'r') as f:
            logs = json.load(f)

        improvements = []
        print(f"🧐 Evaluating {len(logs)} interactions...")

        for entry in logs:
            user_input = entry.get('user', '')
            ai_output = entry.get('assistant', '')
            
            # JUDGEMENT PROMPT
            judge_prompt = f"""
            <|im_start|>system
            Act as a Senior AI Evaluator. Rate the following AI response on a scale of 0-100 based on Creativity, Technical Accuracy, and Humanity.
            If the score is below 85, rewrite the response to be perfect.
            Format JSON: {{"score": 88, "rewrite": "..."}}
            <|im_end|>
            <|im_start|>user
            User: {user_input}
            AI: {ai_output}
            <|im_end|>
            <|im_start|>assistant
            """
            
            try:
                response = generate(self.model, self.tokenizer, prompt=judge_prompt, max_tokens=500, verbose=False)
                # Cleanup JSON
                clean = response.strip().replace("```json", "").replace("```", "")
                evaluation = json.loads(clean)
                
                if evaluation.get('score', 100) < 85:
                    print(f"📉 Low Score ({evaluation['score']}): Improving response...")
                    # Add to training data
                    new_entry = {
                        "messages": [
                            {"role": "user", "content": user_input},
                            {"role": "assistant", "content": evaluation.get('rewrite', ai_output)} # Reinforcement
                        ]
                    }
                    improvements.append(new_entry)
            except Exception as e:
                print(f"⚠️ Eval Error: {e}")

        # Save Dataset
        os.makedirs(os.path.dirname(self.output_dataset), exist_ok=True)
        with open(self.output_dataset, 'a') as f:
            for item in improvements:
                f.write(json.dumps(item) + "\n")
        
        print(f"✅ Turing Cycle Complete. Generated {len(improvements)} improved samples.")

if __name__ == "__main__":
    judge = TuringJudge()
    judge.evaluate_logs()