import logging
import pandas as pd

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def handle_general_ml(query: str):
    """
    Attempts to load a dataset from Hugging Face datasets.
    """
    try:
        from datasets import load_dataset
        logger.info(f"Attempting to load '{query}' from Hugging Face datasets...")
        # Simplification: In a real scenario, we might search specifically or use a specific subset.
        # Here we try to load the dataset by name.
        ds = load_dataset(query)
        logger.info(f"Successfully loaded '{query}' from Hugging Face.")
        return ds
    except Exception as e:
        logger.warning(f"Failed to load '{query}' from Hugging Face: {e}")
        return None

def handle_kaggle(query: str):
    """
    Attempts to download a dataset using opendatasets (Kaggle/Public).
    Note: opendatasets typically requires interactive credentials or kaggle.json.
    """
    try:
        import opendatasets as od
        # opendatasets downloads successfully if provided a URL. 
        # If 'query' is just a name, this might fail without a search step.
        # Ideally, we would need a Kaggle API search here, but opendatasets is for downloading.
        # For this implementation, we assume 'query' might be a direct URL or we attempt a search logic if possible (not native to opendatasets).
        
        # If query is not a URL, this part is tricky with just opendatasets.
        # We will assume the user provides a URL for this specific path as per prompt "Kaggle/Public Links".
        if query.startswith("http"):
             logger.info(f"Attempting to download from {query} using opendatasets...")
             od.download(query, data_dir='./downloads')
             return f"Downloaded {query} to ./downloads"
        else:
            logger.info("Query does not look like a URL. Opendatasets requires a URL.")
            return None
    except Exception as e:
        logger.warning(f"Failed to download with opendatasets: {e}")
        return None

def handle_financial(ticker: str):
    """
    Uses yfinance to get stock data.
    """
    try:
        import yfinance as yf
        logger.info(f"Fetching financial data for {ticker}...")
        ticker_obj = yf.Ticker(ticker)
        # downloading last 1 year data
        hist = ticker_obj.history(period="1y")
        if not hist.empty:
            logger.info(f"Successfully fetched data for {ticker}")
            return hist
        else:
            logger.warning(f"No data found for kicker {ticker}")
            return None
    except Exception as e:
        logger.warning(f"Failed to fetch financial data: {e}")
        return None

def handle_scientific(query: str = None):
    """
    Uses sklearn.datasets to return benchmark data.
    """
    try:
        from sklearn import datasets
        logger.info(f"Attempting to load standard dataset: {query}")
        
        # Mapping common names to sklearn functions
        if query == "iris":
            return datasets.load_iris(as_frame=True).frame
        elif query == "diabetes":
            return datasets.load_diabetes(as_frame=True).frame
        elif query == "digits":
            return datasets.load_digits(as_frame=True).frame
        elif query == "wine":
            return datasets.load_wine(as_frame=True).frame
        elif query == "breast_cancer":
            return datasets.load_breast_cancer(as_frame=True).frame
        else:
            logger.info("Unknown scientific dataset name, defaulting to Iris.")
            return datasets.load_iris(as_frame=True).frame
    except Exception as e:
        logger.warning(f"Failed to load scientific dataset: {e}")
        return None
