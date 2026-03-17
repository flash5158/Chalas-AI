from transformers import Trainer, TrainingArguments
from datasets import load_dataset
from model import QwenModel

def train_model():
    print("Entrenando modelo...")
    dataset = load_dataset("text", data_files={"train": "data/train.txt", "validation": "data/validation.txt"})
    model = QwenModel()
    trainer = Trainer(
        model=model,
        args=TrainingArguments(
            output_dir="models/qwen-7b-chat",
            per_device_train_batch_size=1,
            num_train_epochs=3,
            save_steps=1000,
            save_total_limit=2,
            logging_dir="logs",
            logging_steps=10,
        ),
        train_dataset=dataset["train"],
        eval_dataset=dataset["validation"],
    )
    trainer.train()
    trainer.save_model("models/qwen-7b-chat")
    print("Entrenamiento completado.")
