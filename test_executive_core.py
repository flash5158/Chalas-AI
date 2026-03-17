import sys
import os
# Add src to path
sys.path.append(os.path.abspath("ia-local/src"))

from core.reasoning import ToolSelector, DeepReasoning
from unittest.mock import MagicMock

# Mock Engine
engine = MagicMock()
engine.tool_router.get_tool_definitions.return_value = "Tools: open_app(app_name), close_app(app_name), delete_file(path)"
engine.tool_router.tools = {
    "open_app": {}, "close_app": {}, "delete_file": {}
}

selector = ToolSelector(engine)
reasoning = DeepReasoning(engine)

def test_query(query):
    print(f"\n--- TESTING: '{query}' ---")
    intent = selector.detect_intent(query)
    print(f"INTENT DETECTION: {intent}")
    
    # Test through Reasoning engine too
    resp = reasoning.generate_smart_response(query, system_context="DIRECTIVE: EXECUTIVE KERNEL.")
    print(f"ENGINE RESPONSE: {resp}")

# Force OMP Fix
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

test_query("Cierra antigravity")
test_query("habre safari")
test_query("borra el log")
test_query("hola")
