
import requests
from bs4 import BeautifulSoup
from typing import Optional

def fetch_article(url: str) -> str:
    """
    Fetches the content of a URL and extracts the main text.
    """
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Simple extraction strategy: get all paragraphs
        # In a real impl, might want to use something like trafilatura or readability-lxml
        paragraphs = soup.find_all('p')
        text = "\n\n".join([p.get_text().strip() for p in paragraphs if len(p.get_text().strip()) > 20])
        
        if not text:
            return "Error: Could not extract sufficient text from the article."
            
        return text
    except Exception as e:
        return f"Error fetching article: {str(e)}"
