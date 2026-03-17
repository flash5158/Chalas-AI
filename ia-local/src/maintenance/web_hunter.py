"""
Chalas AI: WebHunter v2 — Elite Knowledge Acquisition Module.
Scrapes documentation hubs, research papers, and industry-leading articles.
Sources include: arXiv, MIT OCW, Google AI Blog, HuggingFace, MDN, OWASP, and more.
"""
import os
import sys
import logging
import requests
import random
import json
import time
from bs4 import BeautifulSoup
from termcolor import colored

class WebHunter:
    def __init__(self, output_dir="data/training/web"):
        self.output_dir = output_dir
        self.headers = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'}
        os.makedirs(self.output_dir, exist_ok=True)

        # ─────────────────────────────────────────────
        # KNOWLEDGE DOMAINS (30 high-value topics)
        # ─────────────────────────────────────────────
        self.topics = [
            # Core CS
            "Advanced Python Design Patterns",
            "Python Concurrency and Asyncio",
            "Algorithm Complexity and Optimization",
            "Data Structures Advanced Implementation",
            "Compiler Design and Interpreters",
            # Systems
            "System Architecture Scalability",
            "Distributed Systems Consensus Algorithms",
            "Operating System Kernel Design",
            "Database Internals and Query Optimization",
            # ML & AI
            "Machine Learning Optimization Techniques",
            "Transformer Architecture Deep Dive",
            "Reinforcement Learning Fundamentals",
            "Graph Neural Networks Applications",
            "Natural Language Processing State of Art",
            "Large Language Model Fine-Tuning",
            # Image Generation & Vision
            "Stable Diffusion Architecture Internals",
            "Prompt Engineering for AI Art",
            "Diffusion Models Mathematical Foundation",
            "Computer Vision Object Detection",
            "Generative Adversarial Networks Training",
            # Web & Frontend
            "React.js Performance Optimization",
            "WebAssembly Systems Programming",
            "TypeScript Advanced Type System",
            # Security
            "Cybersecurity Red Teaming Techniques",
            "OWASP Top 10 Vulnerabilities",
            "Cryptography Applied Protocols",
            # Emerging
            "Rust Memory Safety Zero Cost Abstractions",
            "Quantum Computing Algorithms",
            "Bioinformatics Sequence Alignment",
            "Robotics Motion Planning Algorithms",
        ]

        # ─────────────────────────────────────────────
        # ELITE SOURCE REGISTRY
        # Each topic maps to 3-5 high-authority URLs.
        # Sources: Official docs, research hubs, university courses,
        # industry blogs, and Wikipedia deep articles.
        # ─────────────────────────────────────────────
        self.source_registry = {
            # ── PYTHON ──
            "Advanced Python Design Patterns": [
                "https://docs.python.org/3/howto/descriptor.html",
                "https://docs.python.org/3/howto/functional.html",
                "https://peps.python.org/pep-0008/",
                "https://en.wikipedia.org/wiki/Software_design_pattern",
                "https://docs.python.org/3/library/abc.html",
            ],
            "Python Concurrency and Asyncio": [
                "https://docs.python.org/3/library/asyncio.html",
                "https://docs.python.org/3/library/concurrent.futures.html",
                "https://docs.python.org/3/howto/logging-cookbook.html",
                "https://en.wikipedia.org/wiki/Asynchronous_I/O",
            ],
            # ── ALGORITHMS ──
            "Algorithm Complexity and Optimization": [
                "https://en.wikipedia.org/wiki/Time_complexity",
                "https://en.wikipedia.org/wiki/Dynamic_programming",
                "https://en.wikipedia.org/wiki/Graph_traversal",
                "https://en.wikipedia.org/wiki/Sorting_algorithm",
            ],
            "Data Structures Advanced Implementation": [
                "https://en.wikipedia.org/wiki/Red%E2%80%93black_tree",
                "https://en.wikipedia.org/wiki/B-tree",
                "https://en.wikipedia.org/wiki/Hash_table",
                "https://en.wikipedia.org/wiki/Bloom_filter",
                "https://en.wikipedia.org/wiki/Skip_list",
            ],
            "Compiler Design and Interpreters": [
                "https://en.wikipedia.org/wiki/Compiler",
                "https://en.wikipedia.org/wiki/Abstract_syntax_tree",
                "https://en.wikipedia.org/wiki/LL_parser",
                "https://docs.python.org/3/library/ast.html",
            ],
            # ── SYSTEMS ──
            "System Architecture Scalability": [
                "https://en.wikipedia.org/wiki/Scalability",
                "https://en.wikipedia.org/wiki/Load_balancing_(computing)",
                "https://en.wikipedia.org/wiki/Microservices",
                "https://en.wikipedia.org/wiki/CAP_theorem",
            ],
            "Distributed Systems Consensus Algorithms": [
                "https://en.wikipedia.org/wiki/Raft_(algorithm)",
                "https://en.wikipedia.org/wiki/Paxos_(computer_science)",
                "https://en.wikipedia.org/wiki/Byzantine_fault",
                "https://en.wikipedia.org/wiki/Consensus_(computer_science)",
            ],
            "Operating System Kernel Design": [
                "https://en.wikipedia.org/wiki/Kernel_(operating_system)",
                "https://en.wikipedia.org/wiki/Virtual_memory",
                "https://en.wikipedia.org/wiki/Process_scheduler",
                "https://en.wikipedia.org/wiki/Interrupt_handler",
            ],
            "Database Internals and Query Optimization": [
                "https://en.wikipedia.org/wiki/Database_index",
                "https://en.wikipedia.org/wiki/Query_optimization",
                "https://en.wikipedia.org/wiki/ACID",
                "https://en.wikipedia.org/wiki/Write-ahead_logging",
                "https://www.postgresql.org/docs/current/indexes.html",
            ],
            # ── ML & AI ──
            "Machine Learning Optimization Techniques": [
                "https://pytorch.org/tutorials/",
                "https://scikit-learn.org/stable/user_guide.html",
                "https://en.wikipedia.org/wiki/Gradient_descent",
                "https://en.wikipedia.org/wiki/Backpropagation",
                "https://huggingface.co/docs/transformers/index",
            ],
            "Transformer Architecture Deep Dive": [
                "https://en.wikipedia.org/wiki/Transformer_(deep_learning_architecture)",
                "https://huggingface.co/docs/transformers/model_doc/bert",
                "https://en.wikipedia.org/wiki/Attention_(machine_learning)",
                "https://huggingface.co/docs/transformers/model_doc/gpt2",
            ],
            "Reinforcement Learning Fundamentals": [
                "https://en.wikipedia.org/wiki/Reinforcement_learning",
                "https://en.wikipedia.org/wiki/Q-learning",
                "https://en.wikipedia.org/wiki/Markov_decision_process",
                "https://en.wikipedia.org/wiki/Multi-armed_bandit",
            ],
            "Graph Neural Networks Applications": [
                "https://en.wikipedia.org/wiki/Graph_neural_network",
                "https://pytorch-geometric.readthedocs.io/en/latest/",
                "https://en.wikipedia.org/wiki/Message_passing_(computer_science)",
            ],
            "Natural Language Processing State of Art": [
                "https://en.wikipedia.org/wiki/Natural_language_processing",
                "https://en.wikipedia.org/wiki/Word_embedding",
                "https://en.wikipedia.org/wiki/Named-entity_recognition",
                "https://huggingface.co/docs/transformers/tasks/sequence_classification",
            ],
            "Large Language Model Fine-Tuning": [
                "https://huggingface.co/docs/transformers/training",
                "https://huggingface.co/docs/peft/index",
                "https://en.wikipedia.org/wiki/Fine-tuning_(deep_learning)",
                "https://en.wikipedia.org/wiki/Large_language_model",
                "https://huggingface.co/docs/trl/index",
            ],
            # ── IMAGE GEN ──
            "Stable Diffusion Architecture Internals": [
                "https://huggingface.co/docs/diffusers/index",
                "https://en.wikipedia.org/wiki/Stable_Diffusion",
                "https://huggingface.co/docs/diffusers/using-diffusers/loading",
                "https://en.wikipedia.org/wiki/Latent_diffusion_model",
            ],
            "Prompt Engineering for AI Art": [
                "https://en.wikipedia.org/wiki/Prompt_engineering",
                "https://huggingface.co/docs/diffusers/using-diffusers/write_own_pipeline",
                "https://huggingface.co/docs/diffusers/stable_diffusion",
            ],
            "Diffusion Models Mathematical Foundation": [
                "https://en.wikipedia.org/wiki/Diffusion_model",
                "https://en.wikipedia.org/wiki/Denoising_diffusion_probabilistic_model",
                "https://huggingface.co/docs/diffusers/api/schedulers/overview",
            ],
            "Computer Vision Object Detection": [
                "https://en.wikipedia.org/wiki/Object_detection",
                "https://en.wikipedia.org/wiki/Convolutional_neural_network",
                "https://en.wikipedia.org/wiki/YOLO_(object_detection)",
                "https://pytorch.org/vision/stable/index.html",
            ],
            "Generative Adversarial Networks Training": [
                "https://en.wikipedia.org/wiki/Generative_adversarial_network",
                "https://pytorch.org/tutorials/beginner/dcgan_faces_tutorial.html",
                "https://en.wikipedia.org/wiki/Variational_autoencoder",
            ],
            # ── WEB & FRONTEND ──
            "React.js Performance Optimization": [
                "https://react.dev/learn",
                "https://react.dev/reference/react",
                "https://react.dev/learn/render-and-commit",
                "https://developer.mozilla.org/en-US/docs/Web/Performance",
            ],
            "WebAssembly Systems Programming": [
                "https://developer.mozilla.org/en-US/docs/WebAssembly",
                "https://en.wikipedia.org/wiki/WebAssembly",
                "https://webassembly.org/docs/semantics/",
            ],
            "TypeScript Advanced Type System": [
                "https://www.typescriptlang.org/docs/handbook/2/types-from-types.html",
                "https://www.typescriptlang.org/docs/handbook/2/generics.html",
                "https://www.typescriptlang.org/docs/handbook/utility-types.html",
                "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide",
            ],
            # ── SECURITY ──
            "Cybersecurity Red Teaming Techniques": [
                "https://en.wikipedia.org/wiki/Red_team",
                "https://en.wikipedia.org/wiki/Penetration_test",
                "https://owasp.org/www-project-web-security-testing-guide/",
                "https://en.wikipedia.org/wiki/Social_engineering_(security)",
            ],
            "OWASP Top 10 Vulnerabilities": [
                "https://owasp.org/www-project-top-ten/",
                "https://en.wikipedia.org/wiki/SQL_injection",
                "https://en.wikipedia.org/wiki/Cross-site_scripting",
                "https://en.wikipedia.org/wiki/Cross-site_request_forgery",
            ],
            "Cryptography Applied Protocols": [
                "https://en.wikipedia.org/wiki/Public-key_cryptography",
                "https://en.wikipedia.org/wiki/Transport_Layer_Security",
                "https://en.wikipedia.org/wiki/Advanced_Encryption_Standard",
                "https://en.wikipedia.org/wiki/Elliptic-curve_cryptography",
            ],
            # ── EMERGING ──
            "Rust Memory Safety Zero Cost Abstractions": [
                "https://doc.rust-lang.org/book/",
                "https://doc.rust-lang.org/nomicon/",
                "https://en.wikipedia.org/wiki/Rust_(programming_language)",
                "https://doc.rust-lang.org/book/ch04-00-understanding-ownership.html",
            ],
            "Quantum Computing Algorithms": [
                "https://en.wikipedia.org/wiki/Quantum_computing",
                "https://en.wikipedia.org/wiki/Shor%27s_algorithm",
                "https://en.wikipedia.org/wiki/Grover%27s_algorithm",
                "https://en.wikipedia.org/wiki/Quantum_error_correction",
            ],
            "Bioinformatics Sequence Alignment": [
                "https://en.wikipedia.org/wiki/Bioinformatics",
                "https://en.wikipedia.org/wiki/Sequence_alignment",
                "https://en.wikipedia.org/wiki/BLAST_(biotechnology)",
                "https://en.wikipedia.org/wiki/Hidden_Markov_model",
            ],
            "Robotics Motion Planning Algorithms": [
                "https://en.wikipedia.org/wiki/Motion_planning",
                "https://en.wikipedia.org/wiki/Simultaneous_localization_and_mapping",
                "https://en.wikipedia.org/wiki/A*_search_algorithm",
                "https://en.wikipedia.org/wiki/Rapidly_exploring_random_tree",
            ],
            # ── ADVANCED CURRICULUM (Sleep Mode v3) ──
            "Proximal Policy Optimization Reinforcement Learning": [
                "https://en.wikipedia.org/wiki/Proximal_policy_optimization",
                "https://en.wikipedia.org/wiki/Reinforcement_learning_from_human_feedback",
                "https://en.wikipedia.org/wiki/Policy_gradient_methods",
            ],
            "Memory Efficient Attention Mechanisms": [
                "https://en.wikipedia.org/wiki/Attention_(machine_learning)",
                "https://en.wikipedia.org/wiki/Transformer_(deep_learning_architecture)",
                "https://en.wikipedia.org/wiki/Recurrent_neural_network",
            ],
            "Mixture of Experts Architecture": [
                "https://en.wikipedia.org/wiki/Mixture_of_experts",
                "https://en.wikipedia.org/wiki/Ensemble_learning",
                "https://en.wikipedia.org/wiki/Gating_network",
            ],
            "Model Distillation and Compression": [
                "https://en.wikipedia.org/wiki/Knowledge_distillation",
                "https://en.wikipedia.org/wiki/Pruning_(neural_networks)",
                "https://en.wikipedia.org/wiki/Quantization_(signal_processing)",
            ],
            "LoRA Fine-tuning Best Practices": [
                "https://en.wikipedia.org/wiki/Fine-tuning_(deep_learning)",
                "https://en.wikipedia.org/wiki/Low-rank_approximation",
                "https://huggingface.co/docs/peft/index",
            ],
            "Direct Preference Optimization DPO": [
                "https://en.wikipedia.org/wiki/Reinforcement_learning_from_human_feedback",
                "https://en.wikipedia.org/wiki/Preference_learning",
                "https://en.wikipedia.org/wiki/Large_language_model",
            ],
            "Self-Correction in AI Reasoning Chains": [
                "https://en.wikipedia.org/wiki/Chain-of-thought_prompting",
                "https://en.wikipedia.org/wiki/Automated_reasoning",
                "https://en.wikipedia.org/wiki/Self-supervised_learning",
            ],
            "Chain of Thought Prompting Techniques": [
                "https://en.wikipedia.org/wiki/Chain-of-thought_prompting",
                "https://en.wikipedia.org/wiki/Prompt_engineering",
                "https://en.wikipedia.org/wiki/Few-shot_learning",
            ],
            "Retrieval Augmented Generation Advanced Patterns": [
                "https://en.wikipedia.org/wiki/Retrieval-augmented_generation",
                "https://en.wikipedia.org/wiki/Information_retrieval",
                "https://en.wikipedia.org/wiki/Vector_database",
            ],
            "CUDA Kernel Optimization for LLMs": [
                "https://en.wikipedia.org/wiki/CUDA",
                "https://en.wikipedia.org/wiki/General-purpose_computing_on_graphics_processing_units",
                "https://en.wikipedia.org/wiki/Parallel_computing",
            ],
            "Quantization Techniques for Neural Networks": [
                "https://en.wikipedia.org/wiki/Quantization_(signal_processing)",
                "https://en.wikipedia.org/wiki/Fixed-point_arithmetic",
                "https://en.wikipedia.org/wiki/Neural_network_compression",
            ],
            "Flash Attention Algorithm Implementation": [
                "https://en.wikipedia.org/wiki/Attention_(machine_learning)",
                "https://en.wikipedia.org/wiki/GPU_computing",
                "https://en.wikipedia.org/wiki/Memory_hierarchy",
            ],
            "AutoGPT Autonomous Agent Architectures": [
                "https://en.wikipedia.org/wiki/Large_language_model",
                "https://en.wikipedia.org/wiki/Intelligent_agent",
                "https://en.wikipedia.org/wiki/Multi-agent_system",
            ],
            "Symbolic AI integration with LLMs": [
                "https://en.wikipedia.org/wiki/Symbolic_artificial_intelligence",
                "https://en.wikipedia.org/wiki/Neuro-symbolic_AI",
                "https://en.wikipedia.org/wiki/Knowledge_representation_and_reasoning",
            ],
            "Tool-Using Language Models Architecture": [
                "https://en.wikipedia.org/wiki/Large_language_model",
                "https://en.wikipedia.org/wiki/Intelligent_agent",
                "https://en.wikipedia.org/wiki/Natural_language_understanding",
            ],
        }

    def hunt(self, specific_topic=None):
        """Actively searches the internet for high-quality knowledge."""
        print(colored("🕸️ WebHunter v2: Scanning the horizon for elite knowledge...", "cyan"))
        
        # 1. Pick a topic
        if specific_topic:
             topic = specific_topic
             print(colored(f"🎯 Targeted Hunt Initiated: {topic}", "magenta", attrs=["bold"]))
        else:
             topic = random.choice(self.topics)
             print(colored(f"🎯 Opportunity Target: {topic}", "magenta"))
        
        # 2. Get elite sources for this topic
        targets = self.source_registry.get(topic, self._fallback_search(topic))
        
        # 3. Scrape each source
        new_data = []
        for url in targets:
            try:
                print(f"  📡 Infiltrating: {url}")
                content = self._scrape_url(url)
                if content and len(content) > 1000:
                    new_data.append({
                        "topic": topic,
                        "source": url,
                        "content": content,
                        "timestamp": int(time.time())
                    })
                    print(colored(f"    ✅ Extracted {len(content)} bytes of knowledge.", "green"))
                else:
                    print(colored(f"    ⚠️ Low signal ({len(content) if content else 0} bytes). Skipping.", "yellow"))
                
                time.sleep(2)  # Respect rate limits
            except Exception as e:
                print(colored(f"    ❌ Connection failed: {e}", "red"))
        
        # 4. Also query Wikipedia API for deeper knowledge on the topic
        wiki_data = self._wikipedia_deep_search(topic)
        new_data.extend(wiki_data)
        
        # 5. Save
        if new_data:
            timestamp = int(time.time())
            filename = os.path.join(self.output_dir, f"knowledge_{timestamp}.jsonl")
            with open(filename, "w") as f:
                for entry in new_data:
                    f.write(json.dumps(entry) + "\n")
            print(colored(f"💾 Knowledge Secured: {len(new_data)} articles saved to {filename}", "green"))
            return filename
        else:
            print(colored("⚠️ Mission Failed: No viable knowledge found this cycle.", "red"))
            return None

    def _fallback_search(self, topic):
        """Fallback: use Wikipedia API to find relevant pages."""
        print(colored(f"  🔍 No preset sources. Using Wikipedia API fallback...", "yellow"))
        try:
            url = "https://en.wikipedia.org/w/api.php"
            params = {
                "action": "query",
                "format": "json",
                "list": "search",
                "srsearch": topic,
                "srlimit": 3
            }
            headers = {
                "User-Agent": "ChalasAI/1.0 (http://chalas.ai/bot; bot@chalas.ai)",
                "Accept": "application/json"
            }
            resp = requests.get(url, params=params, headers=headers, timeout=10)
            if resp.status_code != 200:
                print(colored(f"    ⚠️ Wikipedia API returned {resp.status_code}", "yellow"))
                return [f"https://en.wikipedia.org/wiki/{topic.replace(' ', '_')}"]
            try:
                data = resp.json()
            except json.JSONDecodeError:
                print(colored(f"    ⚠️ Wikipedia returned non-JSON (rate limit?). Using direct URL.", "yellow"))
                return [f"https://en.wikipedia.org/wiki/{topic.replace(' ', '_')}"]
            titles = [item["title"] for item in data.get("query", {}).get("search", [])]
            if not titles:
                return [f"https://en.wikipedia.org/wiki/{topic.replace(' ', '_')}"]
            return [f"https://en.wikipedia.org/wiki/{t.replace(' ', '_')}" for t in titles]
        except Exception as e:
            print(colored(f"    ❌ Fallback search error: {e}", "red"))
            return [f"https://en.wikipedia.org/wiki/{topic.replace(' ', '_')}"]

    def _wikipedia_deep_search(self, topic):
        """Uses Wikipedia API to fetch full article content on the topic."""
        print(colored(f"  📚 Querying Wikipedia API for '{topic}'...", "cyan"))
        results = []
        try:
            url = "https://en.wikipedia.org/w/api.php"
            params = {
                "action": "query",
                "format": "json",
                "list": "search",
                "srsearch": topic,
                "srlimit": 3
            }
            headers = {
                "User-Agent": "ChalasAI/1.0 (http://chalas.ai/bot; bot@chalas.ai)",
                "Accept": "application/json"
            }
            resp = requests.get(url, params=params, headers=headers, timeout=10)
            if resp.status_code != 200:
                print(colored(f"    ⚠️ Wikipedia API Error: {resp.status_code}", "yellow"))
                return []
            
            try:
                data = resp.json()
            except json.JSONDecodeError:
                print(colored("    ⚠️ Wikipedia returned non-JSON response (likely rate limit). Skipping.", "yellow"))
                return []
            
            for item in data.get("query", {}).get("search", []):
                page_id = item["pageid"]
                title = item["title"]
                
                content_params = {
                    "action": "query",
                    "format": "json",
                    "prop": "extracts",
                    "pageids": page_id,
                    "explaintext": True
                }
                content_resp = requests.get(url, params=content_params, headers=headers, timeout=10)
                try:
                    content_data = content_resp.json()
                except json.JSONDecodeError:
                    continue
                
                page = content_data["query"]["pages"][str(page_id)]
                content = page.get("extract", "")
                
                if len(content) > 500:
                    print(colored(f"    📖 Wikipedia: '{title}' ({len(content)} chars)", "green"))
                    results.append({
                        "topic": topic,
                        "source": f"https://en.wikipedia.org/wiki/{title.replace(' ', '_')}",
                        "content": content,
                        "timestamp": int(time.time())
                    })
                    
                time.sleep(1)
                    
        except Exception as e:
            print(colored(f"    ❌ Wikipedia API error: {e}", "red"))
        
        return results

    def _scrape_url(self, url):
        """Scrapes clean text content from a URL."""
        try:
            resp = requests.get(url, headers=self.headers, timeout=15)
            if resp.status_code == 200:
                soup = BeautifulSoup(resp.text, "html.parser")
                # Remove noise
                for tag in soup(["script", "style", "nav", "footer", "header", "aside", "form"]):
                    tag.decompose()
                text = soup.get_text(separator=" ", strip=True)
                # Limit to 50KB per article to avoid bloat
                return text[:50000]
        except Exception:
            return None
        return None

if __name__ == "__main__":
    hunter = WebHunter()
    hunter.hunt()
