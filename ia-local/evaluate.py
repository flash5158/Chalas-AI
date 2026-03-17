from transformers import pipeline
from datasets import load_dataset

def evaluate_model():
    print("Evaluando modelo...")
    dataset = load_dataset("text", data_files={"test": "data/test.txt"})
    generator = pipeline("text-generation", model="models/qwen-7b-chat")
    for text in dataset["test"]:
        response = generator(text, max_length=200)
        print("IA: " + response)
    print("Evaluación completada.")
