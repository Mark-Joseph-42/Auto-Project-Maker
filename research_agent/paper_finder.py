import logging
import requests
import xml.etree.ElementTree as ET
import random

logger = logging.getLogger(__name__)

class PaperFinder:
    """
    Finds research papers from ArXiv API.
    """
    ARXIV_API_URL = "http://export.arxiv.org/api/query"

    MAX_RESULTS = 50 
    
    # List of diverse CS topics: AI, Vision, Robotics, Security, Software Eng, Networking
    TOPICS = ["cs.AI", "cs.CV", "cs.RO", "cs.CR", "cs.SE", "cs.NI", "cs.LG", "cs.CL"]

    def find_latest_paper(self, topic: str = None, max_results: int = 50) -> str:
        """
        Fetches the latest papers for a topic and returns the text content (Title + Abstract)
        of a random selection from the top results.
        """
        if not topic:
             topic = random.choice(self.TOPICS)
             
        params = {
            "search_query": f"cat:{topic}",
            "start": 0,
            "max_results": max_results,
            "sortBy": "submittedDate",
            "sortOrder": "descending"
        }
        
        try:
            logger.info(f"PAPER_FINDER: Searching ArXiv for {topic}...")
            response = requests.get(self.ARXIV_API_URL, params=params, timeout=10)
            if response.status_code == 200:
                return self._parse_arxiv_response(response.text)
            else:
                logger.error(f"PAPER_FINDER: Failed to fetch from ArXiv. Status: {response.status_code}")
                return None
        except Exception as e:
            logger.error(f"PAPER_FINDER: Error searching ArXiv: {e}")
            return None

    def _parse_arxiv_response(self, xml_data: str) -> str:
        """
        Parses ArXiv XML response and combines Title + Abstract.
        """
        try:
            root = ET.fromstring(xml_data)
            # Namespace for atom
            ns = {'atom': 'http://www.w3.org/2005/Atom'}
            
            entries = root.findall('atom:entry', ns)
            if not entries:
                return None
                
            # Pick a random paper from the fetched batch to vary the output if run multiple times
            entry = random.choice(entries)
            
            title = entry.find('atom:title', ns).text.strip().replace('\n', ' ')
            summary = entry.find('atom:summary', ns).text.strip().replace('\n', ' ')
            authors = [a.find('atom:name', ns).text for a in entry.findall('atom:author', ns)]
            
            # Format as a "Paper Content" string
            paper_text = f"""
            Title: {title}
            Authors: {', '.join(authors)}
            
            Abstract:
            {summary}
            
            (Source: ArXiv API)
            """
            logger.info(f"PAPER_FINDER: Found paper '{title}'")
            return paper_text
            
        except ET.ParseError as e:
            logger.error(f"PAPER_FINDER: XML Parse Error: {e}")
            return None
