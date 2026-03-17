import arxiv
import requests
import json
from datetime import datetime, timedelta

# Configuration - Tailor these to your high-conviction themes
KEYWORDS = ["GPU optimization", "inference efficiency", "vLLM", "Triton", "compute abstraction"]
CATEGORIES = ['cs.AI', 'cs.LG', 'cs.DC'] # AI, Learning, Distributed Computing

def fetch_arxiv_papers():
    """Scouts arXiv for new technical papers based on keywords."""
    client = arxiv.Client()
    search_query = ' OR '.join([f'abs:"{k}"' for k in KEYWORDS])
    
    search = arxiv.Search(
        query=search_query,
        max_results=10,
        sort_by=arxiv.SortCriterion.SubmittedDate
    )

    papers = []
    for result in client.results(search):
        # Only grab papers from the last 48 hours for a daily schedule
        if result.published > datetime.now(result.published.tzinfo) - timedelta(days=2):
            papers.append({
                "title": result.title,
                "url": result.pdf_url,
                "summary": result.summary[:500] + "...",
                "id": result.entry_id.split('/')[-1]
            })
    return papers

def get_influence_metrics(arxiv_id):
    """Checks Semantic Scholar for citation velocity/influence."""
    url = f"https://api.semanticscholar.org/graph/v1/paper/ArXiv:{arxiv_id}?fields=citationCount,influentialCitationCount,vulnerabilityStatus"
    try:
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            data = response.json()
            return {
                "citations": data.get("citationCount", 0),
                "influential_citations": data.get("influentialCitationCount", 0)
            }
    except:
        return {"citations": 0, "influential_citations": 0}
    return {"citations": 0, "influential_citations": 0}

def scout_loop():
    print(f"--- Discovery Loop Started: {datetime.now()} ---")
    raw_papers = fetch_arxiv_papers()
    discovery_report = []

    for paper in raw_papers:
        metrics = get_influence_metrics(paper['id'])
        
        # Logic: If it's brand new (0 citations) but hits keywords, we keep it.
        # If it has influential citations already, it's a "Must-Read".
        discovery_report.append({
            "title": paper['title'],
            "metrics": metrics,
            "url": paper['url'],
            "scout_priority": "High" if metrics['influential_citations'] > 0 else "Medium"
        })

    # Output for the next agent in the loop (The Architect)
    print(json.dumps(discovery_report, indent=2))
    return discovery_report

if __name__ == "__main__":
    scout_loop()