import sys
import os
import json

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from core.tool_router import ToolRouter

class MockEngine:
    def __init__(self):
        self.code_awareness = None
        self.zim = None
        self.knowledge = None
        self.swarm = None

def test_robust_parsing():
    engine = MockEngine()
    router = ToolRouter(engine)
    
    # Mock implementations to avoid side effects
    router.tools["generate_document"]["execute"] = lambda **kwargs: f"Doc Generated: {kwargs}"
    router.tools["search_knowledge"]["execute"] = lambda **kwargs: f"Knowledge Searched: {kwargs}"
    router.tools["deploy_swarm"]["execute"] = lambda **kwargs: f"Swarm Deployed: {kwargs}"
    
    # Test Case from User Logs
    malformed_output = """
    CHALAS AI > <tool_call>generate_document</tool_call>
    {'name': 'generate_document', 'args': {'content': 'Photo synthesis essay', 'format': 'pdf'}}</tool_call>

    <tool_call>search_knowledge</tool_call>
    {'name': 'search_knowledge', 'args': {'query': 'photo synthesis'}}</tool_call>

    <tool_call>deploy_swarm</tool_call>
    {'name': 'deploy_swarm', 'args': {'mission': 'investigate and audit photo synthesis', 'roles': ['researcher', 'security']}}</tool_call>
    """
    
    print("Testing malformed multi-call parsing...")
    results = router.handle_tool_calls(malformed_output)
    
    print(f"Results found: {len(results)}")
    for r in results:
        print(f"- Tool: {r['tool']}, Result: {r['result']}")
    
    assert len(results) >= 3, "Should have extracted at least 3 tool calls"
    assert any("generate_document" in str(r) for r in results)
    assert any("search_knowledge" in str(r) for r in results)
    assert any("deploy_swarm" in str(r) for r in results)
    
    print("\nSUCCESS: Robust parser handled the malformed user logs!")

if __name__ == "__main__":
    test_robust_parsing()
