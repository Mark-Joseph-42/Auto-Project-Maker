# Python code
import numpy as np
import pandas as pd

def load_or_generate_sample_data(filepath="sample_data.csv"):
    """
    Loads data from a CSV file or generates sample data if the file does not exist.

    Args:
        filepath (str): The path to the CSV file.

    Returns:
        pandas.DataFrame: The loaded or generated data.
    """
    try:
        data = pd.read_csv(filepath)
        return data
    except FileNotFoundError:
        print(f"File not found: {filepath}. Generating sample data.")
        # Generate synthetic data
        num_samples = 100
        data = pd.DataFrame({
            'feature1': np.random.rand(num_samples),
            'feature2': np.random.rand(num_samples),
            'feature3': np.random.rand(num_samples),
            'label': np.random.randint(0, 2, num_samples)  # Binary classification
        })
        data.to_csv(filepath, index=False)
        return data

def preprocess_data(data):
    """
    Preprocesses the data by handling NaN values and normalizing the features.

    Args:
        data (pandas.DataFrame): The input data.

    Returns:
        pandas.DataFrame: The preprocessed data.
    """
    # Handle NaN values by filling with the mean
    data = data.fillna(data.mean())

    # Normalize the features
    for column in data.columns:
        if data[column].dtype in ['int64', 'float64']:
            min_val = data[column].min()
            max_val = data[column].max()
            if min_val != max_val:  # Avoid division by zero
                data[column] = (data[column] - min_val) / (max_val - min_val)
            else:
                data[column] = 0  # Set to 0 if min and max are equal

    return data

def load_and_preprocess_data(filepath="sample_data.csv"):
    """
    Loads and preprocesses the data.

    Args:
        filepath (str): The path to the CSV file.

    Returns:
        pandas.DataFrame: The preprocessed data.
    """
    data = load_or_generate_sample_data(filepath)
    preprocessed_data = preprocess_data(data)
    return preprocessed_data