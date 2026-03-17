import os
import sys
import logging

# Setup Paths
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

from src.maintenance.deep_scan import DeepScan
from src.maintenance.efficiency import EfficiencyBooster
from src.maintenance.benchmark import CognitiveBenchmark
from src.maintenance.nourisher import AdaptiveNourishment

def main():
    # Logging Setup
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - REPAIR - %(message)s')
    print(">>> INITIATING MAINTENANCE PROTOCOL <<<")

    # 1. DeepScan
    scanner = DeepScan(current_dir)
    scanner.scan()

    # 2. Efficiency
    mechanic = EfficiencyBooster()
    mechanic.optimize_resources()

    # 3. Benchmark
    # Note: We need a live Engine to really test. 
    # Here we instantiate everything but pass None to skip actual inference for safety in this script,
    # or we can try to import the real engine if available.
    benchmarker = CognitiveBenchmark(current_dir)
    score = benchmarker.run_benchmark(engine_instance=None) # Dry run with mock pass

    # 4. Nourishment
    dietician = AdaptiveNourishment(current_dir)
    dietician.nourish(score)

    print(">>> MAINTENANCE CYCLE COMPLETE <<<")

if __name__ == "__main__":
    main()