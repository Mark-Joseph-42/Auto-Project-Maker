import logging
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import os

logger = logging.getLogger(__name__)


def search_open_portals(url: str, output_dir: str = './downloads'):
    """
    Scrapes a given URL for downloadable file links (CSV, JSON, Parquet).
    Downloads the first matching file found.
    """
    logger.info(f"Scanning {url} for datasets...")
    
    target_extensions = ['.csv', '.json', '.parquet', '.xls', '.xlsx']
    
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        
        links = soup.find_all('a', href=True)
        
        for link in links:
            href = link['href']
            full_url = urljoin(url, href)
            
            # check extension
            if any(full_url.lower().endswith(ext) for ext in target_extensions):
                logger.info(f"Found dataset link: {full_url}")
                
                # Attempt download
                try:
                    filename = os.path.basename(full_url)
                    if not filename:
                        filename = "downloaded_data"
                        
                    save_path = os.path.join(output_dir, filename)
                    os.makedirs(output_dir, exist_ok=True)
                    
                    logger.info(f"Downloading to {save_path}...")
                    file_resp = requests.get(full_url, stream=True, timeout=15)
                    file_resp.raise_for_status()
                    
                    with open(save_path, 'wb') as f:
                        for chunk in file_resp.iter_content(chunk_size=8192):
                            f.write(chunk)
                            
                    logger.info(f"Successfully downloaded: {save_path}")
                    return save_path
                except Exception as e:
                    logger.error(f"Failed to download {full_url}: {e}")
                    continue # Try next link
        
        logger.info("No suitable datasets found on the page.")
        return None

    except Exception as e:
        logger.error(f"Error accessing {url}: {e}")
        return None

def search_data_gov(query: str, output_dir: str = './downloads'):
    """
    Searches catalog.data.gov for a dataset matching the query and attempts to download a CSV.
    """
    base_search_url = "https://catalog.data.gov/dataset"
    params = {'q': query, 'sort': 'score desc, name asc'}
    
    logger.info(f"Searching Data.gov for '{query}'...")
    
    try:
        response = requests.get(base_search_url, params=params, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Find dataset titles/links in the search results
        # Usually they are in h3 class="dataset-heading" > a
        dataset_links = soup.find_all('h3', class_='dataset-heading')
        
        for ds_header in dataset_links:
            a_tag = ds_header.find('a')
            if not a_tag: 
                continue
            
            ds_partial_url = a_tag['href']
            ds_full_url = urljoin(base_search_url, ds_partial_url)
            
            logger.info(f"Checking dataset page: {ds_full_url}")
            
            # Now go to that dataset page and look for resources (CSV/JSON)
            # Re-use search_open_portals logic roughly, or specific logic for data.gov
            # Data.gov usually lists resources.
            
            # For simplicity, we can pass this dataset URL to our generic scraper
            # which looks for .csv/.json links.
            saved_path = search_open_portals(ds_full_url, output_dir)
            if saved_path:
                return saved_path
                
        logger.info("No downloadable resources found in top search results on Data.gov.")
        return None
        
    except Exception as e:
        logger.error(f"Error searching Data.gov: {e}")
        return None
