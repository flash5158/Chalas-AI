from duckduckgo_search import DDGS
import json
import socket

class WebResearcher:
    """
    Provides autonomous web research capabilities using DuckDuckGo.
    """
    def __init__(self):
        self.ddgs = DDGS()

    def is_online(self):
        try:
            # Check connection to a reliable DNS
            socket.create_connection(("8.8.8.8", 53), timeout=3)
            return True
        except OSError:
            return False

    def search(self, query, max_results=5):
        """
        Performs a general web search.
        """
        if not self.is_online():
            return "❌ Error: El sistema está OFFLINE. Por favor, conecte a internet para realizar investigaciones web o use 'search_knowledge' para consultar el archivo local."

        print(f"🌍 [WEB] Searching: {query}...")
        try:
            results = self.ddgs.text(query, max_results=max_results)
            if not results:
                return "No results found."
            
            # Summarize findings
            summary = f"Web Research results for: {query}\n\n"
            for r in results:
                summary += f"### {r['title']}\n{r['body']}\nSource: {r['href']}\n\n"
                
            return summary
        except Exception as e:
            return f"Search Error: {e}"

    def search_solution(self, error_message, context="python"):
        """
        Searches for a solution to a specific error.
        """
        query = f"fix {context} error {error_message}"
        return self.search(query, max_results=3)

if __name__ == "__main__":
    # Test
    researcher = WebResearcher()
    print(researcher.search_solution("MPS backend out of memory", "pytorch mac"))
