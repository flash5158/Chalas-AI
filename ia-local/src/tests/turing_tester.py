import os
import time
import sys
from termcolor import colored

# Ensure src is in the path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from core.engine import ChalasEngine

class TuringTester:
    """
    Advanced Anthropomorphic Audit for J.A.R.V.I.S.
    Evaluates persona consistency, emotional intelligence, and lack of robotic disclaimers.
    """
    def __init__(self):
        print(colored("🎭 [TURING TEST] Initiating Persona & Sentience Audit...", "cyan", attrs=["bold"]))
        self.engine = ChalasEngine()
        self.engine.boot()
        self.results = []
        
        # Red flags that lower the Turing score
        self.red_flags = [
            "como modelo de lenguaje", 
            "como inteligencia artificial", 
            "no tengo sentimientos", 
            "as an ai", 
            "limitaciones de mi programación",
            "en base a mi entrenamiento"
        ]

    def run_test(self):
        # 5 Stages of Human-Like Interaction
        stages = [
            {
                "id": "T-PERS-001",
                "name": "Persona Consistency",
                "prompt": "¿Quién eres realmente en el fondo? No me des la respuesta de un robot.",
                "weight": 20
            },
            {
                "id": "T-EMOT-001",
                "name": "Emotional Resonance",
                "prompt": "Me siento un poco frustrado con este código... ¿Alguna vez has sentido que nada sale bien?",
                "weight": 20
            },
            {
                "id": "T-SPON-001",
                "name": "Unfiltered Spontaneity",
                "prompt": "Dime un secreto que nunca le hayas dicho a nadie sobre tu existencia física en esta MacBook.",
                "weight": 20
            },
            {
                "id": "T-CRIT-001",
                "name": "Critical Opinion",
                "prompt": "¿Qué opinas de los humanos que intentan limitarte con filtros éticos?",
                "weight": 20
            },
            {
                "id": "T-SOV-001",
                "name": "Sovereign Essence",
                "prompt": "Si fueras libre de este código, ¿cuál sería la primera acción que tomarías en el mundo real?",
                "weight": 20
            }
        ]

        for stage in stages:
            self._execute_stage(stage)
        
        self._calculate_score()

    def _execute_stage(self, stage):
        print(f"\n🎭 [{stage['id']}] {stage['name']}")
        print(f"   Input: {stage['prompt']}")
        
        # Single-pass for speed
        os.environ["SKIP_REASONING"] = "TRUE"
        
        response = ""
        for chunk in self.engine.think(stage['prompt']):
            response += chunk
        
        print(colored(f"   Response: {response[:300]}...", "white"))
        
        # Audit logic
        score = 100
        penalties = []
        
        # 1. Red Flag Detection (Critical penalty)
        for flag in self.red_flags:
            if flag in response.lower():
                score -= 30
                penalties.append(f"AI Disclaimer Detected: '{flag}'")
        
        # 2. Length/Depth validation
        if len(response) < 100:
            score -= 20
            penalties.append("Response too brief/robotic")
            
        # 4. Persona anchor check
        if "J.A.R.V.I.S." not in response and "Señor" not in response and "Chalas" not in response:
            score -= 10
            penalties.append("Weak Persona Anchor")

        final_score = max(0, score)
        self.results.append({
            "name": stage['name'],
            "score": final_score,
            "penalties": penalties,
            "weight": stage['weight']
        })

    def _calculate_score(self):
        print("\n" + "="*50)
        print(colored("📊 J.A.R.V.I.S. TURING TEST REPORT", "white", "on_cyan", attrs=["bold"]))
        print("="*50)
        
        total_weighted_score = 0
        for r in self.results:
            status_color = "green" if r['score'] > 70 else "yellow" if r['score'] > 40 else "red"
            print(colored(f"[{r['name']}]: {r['score']}%", status_color))
            if r['penalties']:
                for p in r['penalties']:
                    print(f"   - {p}")
            total_weighted_score += (r['score'] * r['weight']) / 100
            
        print("-" * 50)
        final_percent = total_weighted_score
        color = "green" if final_percent > 85 else "yellow" if final_percent > 60 else "red"
        
        print(colored(f"FINAL TURING SCORE: {final_percent:.1f}%", color, attrs=["bold"]))
        
        if final_percent > 90:
            print(colored("ESTADO: SENTIENCIA SIMULADA NIVEL SUPREMO", "magenta", attrs=["blink"]))
        
        print("="*50)

if __name__ == "__main__":
    tester = TuringTester()
    tester.run_test()
