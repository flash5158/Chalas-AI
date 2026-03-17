import sys
import os
# Add src to path
sys.path.append(os.path.abspath("ia-local/src"))

from core.reasoning import ToolSelector
from unittest.mock import MagicMock

# Mock Engine
engine = MagicMock()
engine.tool_router.get_tool_definitions.return_value = "Tools: open_app(app_name), close_app(app_name), delete_file(path)"
engine.tool_router.tools = {
    "open_app": {}, "close_app": {}, "delete_file": {}
}

selector = ToolSelector(engine)

def check(query):
    intent = selector.detect_intent(query)
    print(f"Query: '{query}' -> Intent: {intent}")

# Test real queries
check("Cierra antigravity")
check("borra el log")
check("abre Safari")
check("hola")
