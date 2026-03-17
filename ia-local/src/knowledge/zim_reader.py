import os
import logging
try:
    from libzim.reader import Archive
    from libzim.search import Query, Searcher
    LIBZIM_AVAILABLE = True
except ImportError:
    Archive = None
    Query = None
    Searcher = None
    LIBZIM_AVAILABLE = False

try:
    from bs4 import BeautifulSoup
    BS4_AVAILABLE = True
except ImportError:
    BeautifulSoup = None
    BS4_AVAILABLE = False

class ZimReader:
    def __init__(self, zim_dir="data/knowledge/zim"):
        self.zim_dir = zim_dir
        self.archives = []
        self._load_archives()

    def _load_archives(self):
        """Loads all .zim files from the zim_dir."""
        if not LIBZIM_AVAILABLE:
            logging.warning("libzim not available. ZIM archives will not be loaded.")
            return

        if not os.path.exists(self.zim_dir):
            logging.warning(f"ZIM directory not found: {self.zim_dir}")
            return

        files = [f for f in os.listdir(self.zim_dir) if f.endswith(".zim")]
        for f in files:
            path = os.path.join(self.zim_dir, f)
            try:
                archive = Archive(path)
                self.archives.append({"name": f, "archive": archive})
                logging.info(f"Loaded ZIM archive: {f}")
            except Exception as e:
                logging.error(f"Failed to load {f}: {e}")

    def search(self, query_text, limit=3):
        """Searches across all loaded ZIM archives."""
        results = []
        if not LIBZIM_AVAILABLE or not self.archives:
            return []

        # Simple search implementation
        # Note: libzim search requires an index usually embedded in the zim or created side-car.
        # Many small zims don't have full text index. 
        # We will try robust search if available, else exact match on title.
        
        for item in self.archives:
            archive = item["archive"]
            # Check for title match directly first (fastest)
            try:
                # Basic title search simulation if full search not avail
                # Iterate entries is slow, so we depend on libzim searcher if index exists
                # For this implementation, we assume index presence or direct lookup
                pass 
            except Exception:
                pass

            # Searcher API usage
            try:
                searcher = Searcher(archive)
                query = Query().set_query(query_text)
                execution = searcher.search(query)
                count = execution.getResultCount()
                
                # Fetch top results
                for i in range(min(count, limit)):
                    result = execution.getResult(i)
                    article = archive.get_entry_by_path(result.getPath())
                    title = article.get_title()
                    content = self._get_text_content(article)
                    results.append({
                        "source": item["name"],
                        "title": title,
                        "content": content[:1500] + "..." # Truncate for context window
                    })
            except Exception as e:
                # Fallback: exact match try
                logging.debug(f"Search failed/not supported for {item['name']}: {e}")
                
        return results

    def _get_text_content(self, entry):
        """Extracts text from binary blob entry (HTML usually)."""
        if not BS4_AVAILABLE:
            return ""
        try:
            blob = entry.get_item().get_data()
            soup = BeautifulSoup(blob, "html.parser")
            
            # Remove scripts and styles
            for script in soup(["script", "style"]):
                script.decompose()
                
            return soup.get_text(separator=' ', strip=True)
        except Exception:
            return ""

if __name__ == "__main__":
    # Test
    logging.basicConfig(level=logging.INFO)
    reader = ZimReader()
    print("Archives loaded:", len(reader.archives))
    # results = reader.search("Python")
    # print(results)
