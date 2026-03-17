from transformers import AutoModelForCausalLM, AutoTokenizer
import torch
from train import train_model
from evaluate import evaluate_model

# Cargar modelo y tokenizer
model_name = "Qwen/Qwen2"  # Puedes usar cualquier modelo de lenguaje
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForCausalLM.from_pretrained(model_name)

def interact_with_model(prompt):
    inputs = tokenizer(prompt, return_tensors="pt")
    outputs = model.generate(**inputs, max_length=200)
    response = tokenizer.decode(outputs[0], skip_special_tokens=True)
    print("IA: " + response)

def main():
    print("¡Bienvenido a tu IA local!")
    while True:
        user_input = input("Tú: ")
        if user_input.lower() == "train":
            train_model()
        elif user_input.lower() == "test":
            evaluate_model()
        else:
            interact_with_model(user_input)

if __name__ == "__main__":
    main()
