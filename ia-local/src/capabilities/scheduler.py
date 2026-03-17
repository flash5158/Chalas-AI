import time
import schedule
import threading
from termcolor import colored
from core.engine import ChalasEngine

class BackgroundScheduler:
    def __init__(self, engine: ChalasEngine):
        self.engine = engine
        self._running = False
        self._thread = None
        
    def _run_pending(self):
        while self._running:
            schedule.run_pending()
            time.sleep(1)

    def start(self):
        if self._running:
            return
        self._running = True
        self._thread = threading.Thread(target=self._run_pending, daemon=True)
        self._thread.start()
        print(colored("⏳ [SCHEDULER] Proactive Activity Loop Started.", "green"))

    def stop(self):
        self._running = False
        if self._thread:
            self._thread.join(timeout=2)
            print(colored("⏳ [SCHEDULER] Loop Stopped.", "yellow"))

    def add_routine_task(self, time_str, prompt):
        """
        Programs the engine to 'think' about a prompt at a specific time every day.
        Example: time_str="09:00", prompt="Review my morning emails."
        """
        def job():
            print(colored(f"\n[SCHEDULER] Triggering Scheduled Task: '{prompt}'", "magenta"))
            try:
                # The engine runs the prompt. This will generate output internally.
                # If connected to Telegram, we might want it to broadcast the result,
                # but for now it just runs exactly as if typed in terminal.
                response = self.engine.think(prompt)
                
                # Ideally, if Telegram API is injected we'd send it there,
                # For Sovereign mode, it relies on side effects (like writing a daily summary file).
                print(colored(f"   ↳ Result: {response[:150]}...", "cyan"))
            except Exception as e:
                print(colored(f"   ↳ Scheduled Job Error: {e}", "red"))

        schedule.every().day.at(time_str).do(job)
        print(colored(f"[SCHEDULER] Job added to run everyday at {time_str}", "green"))

    def add_interval_task(self, minutes, prompt):
        """Runs a prompt every X minutes"""
        def job():
            print(colored(f"\n[SCHEDULER] Interval Trigger: '{prompt}'", "magenta"))
            try:
                self.engine.think(prompt)
            except Exception as e:
                print(colored(f"   ↳ Error: {e}", "red"))
                
        schedule.every(minutes).minutes.do(job)
        print(colored(f"[SCHEDULER] Interval job added: every {minutes} mins", "green"))
