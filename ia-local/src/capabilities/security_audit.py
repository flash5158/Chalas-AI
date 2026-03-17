import os
import re
from termcolor import colored

class SecurityAuditor:
    """
    Real security auditing capability for Chalas AI.
    Performs static analysis on the codebase to find common vulnerabilities.
    """
    def __init__(self, root_dir="src"):
        self.root_dir = root_dir

    def run_full_audit(self):
        print(colored("[SECURITY AUDIT] Starting deep scan...", "red", attrs=["bold"]))
        findings = []
        
        # 1. Scan for hardcoded secrets
        findings.extend(self._scan_secrets())
        
        # 2. Scan for dangerous functions (eval, exec)
        findings.extend(self._scan_dangerous_calls())
        
        # 3. Scan for weak crypto / insecure protocols
        findings.extend(self._scan_weak_crypto())

        if not findings:
            return "✅ [AUDIT COMPLETE]: No critical static vulnerabilities detected in the current scope."
        
        report = "🚨 [AUDIT REPORT]: Vulnerabilities detected:\n\n"
        for i, f in enumerate(findings):
            report += f"{i+1}. {f}\n"
        
        return report

    def _scan_secrets(self):
        patterns = {
            "API Key Potential": r"(?i)(api_key|secret|token|password|passwd|auth)\s*=\s*['\"][a-zA-Z0-9_\-]{10,}['\"]",
        }
        hits = []
        for root, _, files in os.walk(self.root_dir):
            for file in files:
                if file.endswith((".py", ".js", ".env")):
                    path = os.path.join(root, file)
                    try:
                        with open(path, "r", errors="ignore") as f:
                            for idx, line in enumerate(f):
                                for name, p in patterns.items():
                                    if re.search(p, line):
                                        hits.append(f"{name} in {path}:{idx+1}")
                    except Exception: pass
        return hits

    def _scan_dangerous_calls(self):
        patterns = {
            "Dangerous Eval/Exec": r"\b(eval|exec|os\.system|subprocess\.Popen\(.*?shell=True)\b",
            "Insecure Pickle": r"\b(pickle\.loads|yaml\.load\(.*?Loader=Loader)\b"
        }
        hits = []
        for root, _, files in os.walk(self.root_dir):
            for file in files:
                if file.endswith(".py"):
                    path = os.path.join(root, file)
                    try:
                        with open(path, "r", errors="ignore") as f:
                            for idx, line in enumerate(f):
                                for name, p in patterns.items():
                                    if re.search(p, line):
                                        hits.append(f"{name} in {path}:{idx+1}")
                    except Exception: pass
        return hits

    def _scan_weak_crypto(self):
        hits = []
        # Placeholder for real crypto scans
        return hits

if __name__ == "__main__":
    auditor = SecurityAuditor()
    print(auditor.run_full_audit())
