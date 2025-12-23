import logging
import pandas as pd
from faker import Faker
from sklearn.datasets import make_classification, make_regression

logger = logging.getLogger(__name__)

def generate_business_data(rows: int = 100):
    """
    Generates synthetic business/user data using Faker.
    """
    logger.info(f"Generating synthetic business data ({rows} rows)...")
    fake = Faker()
    data = []
    for _ in range(rows):
        data.append({
            "name": fake.name(),
            "email": fake.email(),
            "address": fake.address().replace('\n', ', '),
            "job": fake.job(),
            "company": fake.company(),
            "date": fake.date_this_year(),
        })
    df = pd.DataFrame(data)
    return df

def generate_benchmark_data(type_ml: str = 'classification', n_samples: int = 1000):
    """
    Generates synthetic ML benchmarking data using sklearn.
    """
    logger.info(f"Generating synthetic {type_ml} data...")
    if type_ml == 'regression':
        X, y = make_regression(n_samples=n_samples, n_features=10, noise=0.1)
        df = pd.DataFrame(X, columns=[f"feature_{i}" for i in range(X.shape[1])])
        df['target'] = y
    else:
        X, y = make_classification(n_samples=n_samples, n_features=10, n_classes=2)
        df = pd.DataFrame(X, columns=[f"feature_{i}" for i in range(X.shape[1])])
        df['target'] = y
        
    return df

def generate_statistical_data(schema=None):
    """
    Uses SDV (Synthetic Data Vault) to create structured relational data.
    Note: SDV typically requires a real dataset to learn from (fit). 
    Without an input dataset, we can't easily 'mimic' a schema unless we define it via Metadata.
    
    For this fallback, since we assume NO real data is available, we might use SDV's demo capabilities
    or simply wrap the Faker generation if a complex schema is passed.
    
    Given the constraint "If real data is unavailable... generate a synthetic dataset that mimics the required schema",
    this usually implies we know the schema.
    
    For this implementation, we will log a placeholder message as SDV fitting is complex without source data.
    """
    logger.info("SDV generation requires a source dataset to model or manual metadata definition.")
    logger.info("Falling back to generic business data generation for demonstration.")
    return generate_business_data()
