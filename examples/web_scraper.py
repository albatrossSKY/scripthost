import time
from typing import List, Dict, Any

def scrape_website(url: str, search_query: str = "python", max_results: int = 5) -> List[Dict[str, Any]]:
    """
    Simulates crawling a web URL for a search query.
    Prints progress details in stdout and returns a list of matched records.
    
    Args:
        url: Target website URL (e.g., https://github.com).
        search_query: Keyword to locate on the target page.
        max_results: Maximum count of rows to return (default: 5).
    """
    print(f"Connecting to host: {url} ...")
    time.sleep(0.2)
    print("HTTP handshake successful. Response: 200 OK")
    time.sleep(0.1)
    print(f"Scanning document structure for keyword matches containing '{search_query}'...")
    
    results = []
    for i in range(1, max_results + 1):
        time.sleep(0.15)
        print(f" -> MATCH found inside tag <section id='row-{i}'> on line {15 * i}")
        results.append({
            "id": i,
            "tag": "section",
            "snippet": f"Learn more about {search_query} and automation here...",
            "score": round(1.0 - (i * 0.08), 2),
            "active": i % 2 != 0
        })
        
    print(f"Job completed. Extracted {len(results)} records successfully.")
    return results
