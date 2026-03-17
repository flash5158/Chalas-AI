import os
import sys
import logging
import requests
import json
import time
from bs4 import BeautifulSoup

# Real High-Quality Sources
SOURCES = [
    {"topic": "Python Classes", "url": "https://docs.python.org/3/tutorial/classes.html"},
    {"topic": "Python Datastructures", "url": "https://docs.python.org/3/tutorial/datastructures.html"},
    {"topic": "Exceptions", "url": "https://docs.python.org/3/tutorial/errors.html"},
    {"topic": "AsyncIO", "url": "https://docs.python.org/3/library/asyncio.html"}
]

def fetch_data(output_dir):
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - WEBSCOUT - %(message)s')
    logging.info("Starting Massive Knowledge Acquisition...")
    
    knowledge_base = []
    
    headers = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}

    for source in SOURCES:
        try:
            logging.info(f"Scraping: {source['topic']} ({source['url']})")
            response = requests.get(source['url'], headers=headers, timeout=10)
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # Extract main content (heuristics for documentation sites)
                main_content = ""
                article = soup.find('div', {'role': 'main'}) or soup.find('main') or soup.find('body')
                
                if article:
                    # Clean up
                    for script in article(["script", "style"]):
                        script.decompose()
                    main_content = article.get_text(separator='\\n').strip()
                
                # Split huge content into chunks to avoid context window issues later
                chunks = [main_content[i:i+2000] for i in range(0, len(main_content), 2000)]
                
                for i, chunk in enumerate(chunks):
                    knowledge_base.append({
                        "topic": f"{source['topic']} (Part {i+1})",
                        "content": chunk
                    })
                
                logging.info(f"Successfully scraped {len(chunks)} chunks from {source['topic']}")
            else:
                logging.warning(f"Failed to fetch {source['url']}: Status {response.status_code}")
                
            time.sleep(1) # Be polite
            
        except Exception as e:
            logging.error(f"Error scraping {source['url']}: {e}")

    # Fallback/Injection of specific critical knowledge (The 'Simulated' part but kept as high-value seed)
    knowledge_base.append({
        "topic": "Code Safety - Bare Excepts",
        "content": "CRITICAL RULE: Never use bare 'except:' clauses. always use 'except Exception as e:'. " 
                   "Reason: Bare excepts catch SystemExit and KeyboardInterrupt, making processes unkillable."
    })
    
    knowledge_base.append({
        "topic": "Memory Management - Generators",
        "content": "OPTIMIZATION: In Python, always use generators (yield) instead of lists for large datasets to save RAM. "
                   "Example: 'def stream_data(): yield from source' vs 'return [x for x in source]'."
    })

    # Save raw data
    output_path = os.path.join(output_dir, "scraped_knowledge.json")
    with open(output_path, 'w') as f:
        json.dump(knowledge_base, f, indent=2)
    
    logging.info(f"Saved {len(knowledge_base)} knowledge items to {output_path}")

if __name__ == "__main__":
    fetch_data(sys.argv[1] if len(sys.argv) > 1 else ".")