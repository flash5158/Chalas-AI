
import unittest
import os
import sys

# Setup path
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from src.knowledge.zim_reader import ZimReader

class TestOracle(unittest.TestCase):
    def test_zim_initialization(self):
        """Test that ZimReader initializes without crashing even empty."""
        print("\n[TEST] Initializing ZimReader...")
        reader = ZimReader(zim_dir="data/knowledge/zim")
        self.assertIsInstance(reader.archives, list)
        print(f"[PASS] Reader initialized. Archives found: {len(reader.archives)}")

    def test_search_graceful_fail(self):
        """Test that search returns empty list instead of crashing when no zims."""
        reader = ZimReader(zim_dir="data/knowledge/zim")
        results = reader.search("python")
        self.assertEqual(results, [])
        print("[PASS] Graceful search return on empty archive.")

if __name__ == '__main__':
    unittest.main()
