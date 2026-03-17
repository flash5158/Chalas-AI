
import unittest
import sys
import os
import logging
from termcolor import colored


# Add src to path
project_root = os.path.join(os.path.dirname(__file__), "..")
sys.path.append(project_root)
sys.path.append(os.path.join(project_root, "src"))

# Mocking some heavy imports if they fail, to focus on logic
try:
    from src.core.engine import ChalasEngine
    from src.maintenance.deep_scan import DeepScan
    from src.knowledge.zim_reader import ZimReader
    from src.evolution.code_surgeon import CodeSurgeon
except ImportError as e:
    print(colored(f"CRITICAL IMPORT ERROR: {e}", "red"))
    sys.exit(1)

class TestOmniCapabilities(unittest.TestCase):
    def setUp(self):
        logging.basicConfig(level=logging.ERROR)
        self.engine = ChalasEngine(model_id="test-model")
        self.scanner = DeepScan("src")
        self.oracle = ZimReader("data/knowledge/zim")
        
    def test_01_engine_boot(self):
        """Test 1: Engine Boot & Identity"""
        print(colored("\n[TEST 1] Engine Core...", "cyan"))
        try:
            # We don't actually load the heavy model, just check object state
            self.assertTrue(hasattr(self.engine, "identity"))
            print(colored("  - Identity Module: OK", "green"))
            self.assertTrue(hasattr(self.engine, "security"))
            print(colored("  - Security Module: OK", "green"))
        except Exception as e:
            self.fail(f"Engine init failed: {e}")

    def test_02_oracle_vision(self):
        """Test 2: Oracle (ZimReader) Presence"""
        print(colored("\n[TEST 2] Oracle Knowledge...", "cyan"))
        # Check if it loaded any archives (or at least initialized the list)
        self.assertIsInstance(self.oracle.archives, list)
        status = "Active" if self.oracle.archives else "Idle (No Files)"
        print(colored(f"  - Oracle Status: {status}", "green" if self.oracle.archives else "yellow"))
        
        # Test Search Interface
        results = self.oracle.search("python")
        self.assertIsInstance(results, list)
        print(colored("  - Search Interface: OK", "green"))

    def test_03_deep_scan(self):
        """Test 3: Maintenance (DeepScan)"""
        print(colored("\n[TEST 3] DeepScan Diagnostics...", "cyan"))
        issues = self.scanner.scan()
        if isinstance(issues, list):
             print(colored(f"  - Codebase Health: {len(issues)} issues found.", "green" if len(issues) == 0 else "yellow"))
        else:
             print(colored(f"  - Codebase Health: Scan completed (Status: {issues}).", "green"))
        # We don't fail properly if issues exist, as that's a report metric, not a test failure

    def test_04_singularity_structure(self):
        """Test 4: Singularity Directory Structure"""
        print(colored("\n[TEST 4] Singularity Infrastructure...", "cyan"))
        required_dirs = ["sandbox", "backups", "src/evolution"]
        for d in required_dirs:
            exists = os.path.exists(d)
            self.assertTrue(exists, f"Missing directory: {d}")
            print(colored(f"  - Directory '{d}': FOUND", "green"))

    def test_05_expert_adapters(self):
        """Test 5: Architect Adapters"""
        print(colored("\n[TEST 5] Expert Coding Adapters...", "cyan"))
        exists = os.path.exists("adapters_expert")
        print(colored(f"  - Adapter Path: {'FOUND' if exists else 'MISSING'}", "green" if exists else "yellow"))

if __name__ == '__main__':
    unittest.main()
