import os
from src.model_loader import load_model
from mlx_lm import generate

class SkillDeveloper:
    def __init__(self):
         try:
            self.model, self.tokenizer = load_model()
            self.enabled = True
         except Exception as e:
            self.enabled = False

    def analyze_interactions(self, chat_logs):
        if not self.enabled: return

        # Mock logic: look for keywords that suggest missing tools
        required_tools = []
        if "clima" in chat_logs and not os.path.exists("src/tools/weather_tool.py"):
            required_tools.append("weather")
        if "bolsa" in chat_logs and not os.path.exists("src/tools/finance_tool.py"):
            required_tools.append("finance")

        for tool in required_tools:
            self.create_tool(tool)

    def create_tool(self, tool_name):
        print(f"Skill Developer: Creating new tool '{tool_name}'...")
        prompt = f"Write a Python class for a {tool_name} tool. It should have a method 'execute(query)'. Return ONLY the code."
        
        response = generate(self.model, self.tokenizer, prompt=prompt, max_tokens=1024, verbose=False)
        
        filepath = f"src/tools/{tool_name}_tool.py"
        with open(filepath, "w") as f:
            f.write(response)
        
        print(f"Tool created at {filepath}. Injecting into engine...")
        self.register_tool(tool_name)

    def register_tool(self, tool_name):
        # Append import to main.py or engine.py
        target = "src/main.py"
        if os.path.exists(target):
            with open(target, "a") as f:
                f.write(f"\n# Auto-generated import\nfrom src.tools.{tool_name}_tool import *\n")
