
import argparse
import os
import sys
import json
import socket
from termcolor import colored

# Add src to path
sys.path.append(os.path.join(os.getcwd(), "src"))

def is_online():
    try:
        # Check connection to a reliable DNS
        socket.create_connection(("8.8.8.8", 53), timeout=3)
        return True
    except OSError:
        return False

def run_research(topic, output_dir="data/outputs"):
    print(colored(f"🔍 [SERVICE] Starting Background Research for: '{topic}'", "cyan"))
    
    if not is_online():
        print(colored("❌ [SERVICE] No internet connection. Research aborted.", "red"))
        sys.exit(1)

    from capabilities.web_researcher import WebResearcher
    from capabilities.document_generator import DocumentGenerator
    
    try:
        researcher = WebResearcher()
        findings = researcher.search(topic)
        
        report_content = f"# Research Report: {topic}\n\n{findings}"
        doc_gen = DocumentGenerator(output_dir=output_dir)
        filename = f"research_{topic.replace(' ', '_')[:20]}.md"
        result = doc_gen.generate_markdown(report_content, filename=filename)
        
        if "SUCCESS" in result:
            path = os.path.join(output_dir, filename)
            print(colored(f"✅ [SERVICE] Research Completed: {path}", "green"))
            print(f"OUTPUT_PATH:{path}")
            sys.exit(0)
        else:
            print(colored(f"❌ [SERVICE] Report generation failed: {result}", "red"))
            sys.exit(1)

    except Exception as e:
        print(colored(f"❌ [SERVICE] Research Failed: {e}", "red"))
        sys.exit(1)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--topic", required=True, help="Topic to research")
    parser.add_argument("--output_dir", default="data/outputs", help="Output directory")
    args = parser.parse_args()
    
    run_research(args.topic, args.output_dir)
