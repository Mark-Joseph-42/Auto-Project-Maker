import argparse
import logging
import sys
# importing modules assuming they are in the same package (running from parent or installed)
# If running as script, might need sys.path adjustments or relative imports if in package.
# For simplicity in this environment, we assume execution from root.

# If running directly from c:/agent/data_discoverer/main.py, we need to handle imports
if __name__ == "__main__":
    sys.path.append('c:/agent')

from data_discoverer import primary, automated, synthetic

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def get_dataset(query: str, domain: str = 'general'):
    """
    Main entry point to retrieve a dataset based on strategies.
    
    Strategies executed in order:
    1. Primary (Modules)
    2. Automated (Scraping)
    3. Synthetic (Fallback)
    """
    logger.info("--------------------------------------------------")
    logger.info(f"Starting Data Discovery for query: '{query}' (Domain: {domain})")
    logger.info("--------------------------------------------------")

    # --- 1. Primary Retrieval ---
    data = None
    logger.info(">>> Strategy 1: Primary Retrieval (Python Modules)")
    
    if domain == 'financial' or domain == 'economic':
        data = primary.handle_financial(query)
    elif domain == 'scientific' or domain == 'standard':
        data = primary.handle_scientific(query)
    elif domain == 'ml' or domain == 'general':
        # Try HF first
        data = primary.handle_general_ml(query)
        if data is None:
            # Try Kaggle logic if HF fails
            data = primary.handle_kaggle(query)
    
    if data is not None:
        logger.info("SUCCESS: Dataset retrieved via Primary Strategy.")
        return data

    # --- 2. Automated Search ---
    logger.info(">>> Strategy 2: Automated Search (Web Scraping)")
    if query.startswith("http"):
        # If query is a URL, we try to scrape it
        data_path = automated.search_open_portals(query)
        if data_path:
            logger.info("SUCCESS: Dataset downloaded via Automated Search.")
            return data_path
    else:
        logger.info(f"Query is not a URL. Attempting search on Data.gov for '{query}'...")
        data_path = automated.search_data_gov(query)
        if data_path:
            logger.info("SUCCESS: Dataset found and downloaded via Data.gov search.")
            return data_path
        else:
            logger.info("No data found on Data.gov.")

    # --- 3. Synthetic Fallback ---
    logger.info(">>> Strategy 3: Synthetic Fallback (Generation)")
    if domain == 'financial' or domain == 'business':
        data = synthetic.generate_business_data()
    elif domain == 'ml' or domain == 'scientific':
        data = synthetic.generate_benchmark_data()
    else:
        data = synthetic.generate_business_data()
        
    if data is not None:
         logger.info("SUCCESS: Dataset generated via Synthetic Fallback.")
         return data

    logger.error("FAILURE: All strategies exhausted. No dataset found or generated.")
    return None

def main():
    parser = argparse.ArgumentParser(description="Data Discovery & Retrieval Tool")
    parser.add_argument("query", help="Dataset name, ticker, or URL")
    parser.add_argument("--domain", choices=['general', 'ml', 'financial', 'economic', 'scientific', 'standard', 'business'], default='general', help="Domain of the dataset")
    
    args = parser.parse_args()
    
    result = get_dataset(args.query, args.domain)
    
    if result is not None:
        print("\n=== Result Summary ===")
        print(f"Type: {type(result)}")
        if hasattr(result, 'head'):
             print(result.head())
        else:
             print(result)

if __name__ == "__main__":
    main()
