import json
import os
import sys
import logging

def format_data(raw_path, output_path):
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - FORMATTER - %(message)s')
    
    if not os.path.exists(raw_path):
        logging.error(f"Raw data not found: {raw_path}")
        return

    with open(raw_path, 'r') as f:
        raw_data = json.load(f)

    formatted_data = []
    
    for item in raw_data:
        # Transform into CoT (Chain of Thought) format
        entry = {
            "messages": [
                {"role": "user", "content": f"Explain best practices for {item['topic']} and provide a code example."},
                {"role": "assistant", "content": f"Thinking: I need to explain {item['topic']} focusing on reliability and efficiency.\n\n"
                                                 f"Answer: {item['content']}\n\n"
                                                 f"```python\n# Optimized {item['topic']} Example\ndef robust_function():\n    try:\n        process_data()\n    except Exception as e:\n        log_error(e)\n```"}
            ]
        }
        formatted_data.append(entry)

    with open(output_path, 'w') as f:
        for entry in formatted_data:
            f.write(json.dumps(entry) + "\n")
            
    logging.info(f"Formatted {len(formatted_data)} entries to {output_path}")

if __name__ == "__main__":
    if len(sys.argv) > 2:
        format_data(sys.argv[1], sys.argv[2])