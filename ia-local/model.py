from transformers import AutoModelForCausalLM, AutoTokenizer

class QwenModel:
    def __init__(self):
        self.tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen2")
        self.model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen2")

    def generate(self, prompt):
        inputs = self.tokenizer(prompt, return_tensors="pt")
        outputs = self.model.generate(**inputs, max_length=200)
        return self.tokenizer.decode(outputs[0], skip_special_tokens=True)
