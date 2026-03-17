# Your Personal Local AI

This is a fully local, self-improving AI system running on `Qwen 2.5 7B`.

## Features
- **Uncensored**: No safety filters.
- **Memory**: Remembers conversation context.
- **Self-Improving**: Fine-tunes itself every 5 messages.
- **Document Learning**: Reads files from `data/library`.

## How to Use
1. **Chat**: Run `./run_ia.sh`.
2. **Teach**: Put text files in `data/library` and type `/learn` in the chat.
3. **Train**: Type `/train` to manually trigger learning from chat history.

## Technical Details
- Model: `src/model_loader.py` (Default: Qwen/Qwen2.5-7B-Instruct)
- Training: `src/train.py` (LoRA Fine-tuning)
- Memory: `data/history.json`
