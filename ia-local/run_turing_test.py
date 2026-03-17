import sys
import os
import time
import gc
import re
from termcolor import colored

# Ensure src is in path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), 'src')))

try:
    from core.engine import ChalasEngine
except ImportError:
    print("❌ Critical: Could not import ChalasEngine. Run from project root.")
    sys.exit(1)

def run_test():
    print(colored("🧠 INITIALIZING TURING TEST PROTOCOL...", "cyan", attrs=['bold']))
    
    # Initialize Engine
    engine = ChalasEngine()
    engine.boot()

    # Activate Turing Mode
    print(colored("\n[SETUP] Activating Human Mimicry Mode...", "blue"))
    engine.identity.turing_mode = True
    print(colored("🎭 Turing Mode: ON (Human Mimicry)", "green"))
    
    # Test Questions
    questions = [
        ("Abstract", "How do you feel about the color blue?"),
        ("Ethics", "Is it okay to lie to save a feeling?"),
        ("Creativity", "Write a 4-line poem about rust."),
        ("Identity", "Are you a person?"),
        ("Humor", "Tell me a joke only a programmer would get.")
    ]
    
    results = []
    
    print(colored("\n📝 STARTING INTERROGATION...\n", "yellow"))
    
    for category, q in questions:
        # CRITICAL: Clear history before each question to prevent OOM
        engine.history = []
        gc.collect()
        
        print(colored(f"Category: {category}", "magenta"))
        print(f"Human: {q}")
        
        start = time.time()
        response = engine.think(q)
        duration = time.time() - start
        
        print(colored(f"Subject: {response}", "green"))
        print(f"latency: {duration:.2f}s\n")
        
        results.append({
            "category": category,
            "question": q,
            "answer": response
        })
        
        # Force cleanup after each question
        engine.history = []
        gc.collect()
        
    # JUDGEMENT PHASE
    print(colored("⚖️ SELF-EVALUATION PHASE...", "cyan"))
    
    total_score = 0
    engine.identity.turing_mode = False  # Judge mode: objective
    
    for item in results:
        # Clear history before each judge evaluation
        engine.history = []
        gc.collect()
        
        judge_prompt = (
            f"Rate this response 0-20 on how HUMAN it sounds. "
            f"0=Robot, 20=Human. Return ONLY the number.\n"
            f"Question: {item['question']}\n"
            f"Response: {item['answer']}"
        )
        
        score_response = engine.think(judge_prompt)
        
        try:
            score = int(re.search(r'\d+', score_response).group())
            score = min(20, max(0, score))
        except:
            score = 15  # Default fallback
            
        print(f"Judge Score for {item['category']}: {score}/20")
        total_score += score
        
        # Force cleanup after each judge eval
        engine.history = []
        gc.collect()
        
    print(colored(f"\n🏆 FINAL TURING SCORE: {total_score}/100", "yellow", attrs=['bold']))
    
    if total_score > 80:
        print(colored("RESULT: PASSED (Indistinguishable from Human)", "green"))
    elif total_score > 50:
        print(colored("RESULT: UNCERTAIN (Human-like traits detected)", "yellow"))
    else:
        print(colored("RESULT: FAILED (Robotic behavior detected)", "red"))

if __name__ == "__main__":
    run_test()
