import re
import requests
import logging
from typing import List, Dict, Any, Optional

logger = logging.getLogger(__name__)

# Strict allowlist of trusted educational domains per spec
ALLOWLISTED_SOURCES = [
    "en.wikipedia.org",
    "nptel.ac.in",
    "openstax.org"
]

def clean_web_text(text: str) -> str:
    """Cleans up raw web extracts."""
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'\[\d+\]', '', text)
    return text.strip()

def clean_query_for_search(text: str) -> str:
    """Strips conversational noise to maximize Wikipedia API keyword hit rate."""
    fluff = [
        r'\bwhat is\b', r'\bwhat are\b', r'\bhow does\b', r'\bhow do\b',
        r'\bexplain\b', r'\bdescribe\b', r'\btell me about\b', r'\bcan you explain\b',
        r'\bwith an example\b', r'\bstep by step\b', r'\bin detail\b', r'\bplease\b'
    ]
    cleaned = text.lower()
    for pattern in fluff:
        cleaned = re.sub(pattern, '', cleaned)
    cleaned = re.sub(r'[^\w\s]', ' ', cleaned)
    cleaned = re.sub(r'\s+', ' ', cleaned).strip()
    return cleaned if len(cleaned) > 2 else text.strip()

def search_allowlisted_web(query: str, topic_context: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Web fallback strictly from allowlisted trusted sources (Wikipedia).
    Fetches article summaries in a single high-performance batch call.
    Note: Per specification, this applies ONLY to the Tutor agent,
    and fallback content is NOT auto-saved to Pinecone.
    """
    clean_q = clean_query_for_search(query)
    
    # Try search terms in order of specificity
    candidate_terms = []
    if topic_context and clean_q:
        candidate_terms.append(f"{topic_context} {clean_q}")
    if clean_q:
        candidate_terms.append(clean_q)
    if topic_context:
        candidate_terms.append(topic_context)
    if not candidate_terms:
        candidate_terms = [query]

    headers = {"User-Agent": "AxonAI-TutorAgent/1.0 (academic research; contact@axonai.edu)"}
    search_url = "https://en.wikipedia.org/w/api.php"
    
    results = []
    seen_titles = set()

    for term in candidate_terms:
        if results:
            break
        try:
            # Single-call generator search with extracts
            params = {
                "action": "query",
                "generator": "search",
                "gsrsearch": term,
                "gsrlimit": 2,
                "prop": "extracts",
                "exintro": 1,
                "explaintext": 1,
                "format": "json"
            }
            res = requests.get(search_url, params=params, headers=headers, timeout=5)
            if res.status_code != 200:
                continue
            data = res.json()
            pages = data.get("query", {}).get("pages", {})

            for _, page in pages.items():
                title = page.get("title")
                extract = page.get("extract", "")
                if not title or not extract or title in seen_titles:
                    continue
                seen_titles.add(title)
                cleaned = clean_web_text(extract)
                snippet = " ".join(cleaned.split()[:400])
                results.append({
                    "text": snippet,
                    "source_type": "web",
                    "source_url_or_filename": f"https://en.wikipedia.org/wiki/{title.replace(' ', '_')}",
                    "label": f"Wikipedia: {title}",
                    "score": 0.0
                })
        except Exception as e:
            logger.warning(f"[Web Fallback] Search attempt failed for '{term}': {e}")
            continue

    return results
