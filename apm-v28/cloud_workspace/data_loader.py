# Python code
import pandas as pd
import numpy as np

def load_or_generate_sample_data():
    """
    Loads data from a CSV file if it exists, otherwise generates sample data.

    Returns:
        A Pandas DataFrame containing the loan application data.
    """
    try:
        df = pd.read_csv("loan_application_data.csv")
        print("Loaded data from loan_application_data.csv")
        return df
    except FileNotFoundError:
        print("loan_application_data.csv not found. Generating sample data.")
        # Generate sample data
        np.random.seed(42)
        data = {
            'loan_amount': np.random.randint(1000, 100000, 100),
            'credit_score': np.random.randint(300, 850, 100),
            'income': np.random.randint(20000, 150000, 100),
            'debt_to_income_ratio': np.random.rand(100),
            'loan_term': np.random.randint(12, 60, 100),
            'default': np.random.randint(0, 2, 100)  # 0: No Default, 1: Default
        }
        df = pd.DataFrame(data)
        df.to_csv("loan_application_data.csv", index=False) # Save for next time
        return df

def preprocess_data(df):
    """
    Preprocesses the loan application data.

    Args:
        df: A Pandas DataFrame containing the loan application data.

    Returns:
        A Pandas DataFrame containing the preprocessed data.
    """
    # Handle NaN values (impute with median for numerical, mode for categorical)
    for col in df.columns:
        if df[col].isnull().any():
            if pd.api.types.is_numeric_dtype(df[col]):
                df[col].fillna(df[col].median(), inplace=True)
            else:
                df[col].fillna(df[col].mode()[0], inplace=True)

    # Outlier handling (clipping at +/- 3 standard deviations)
    for col in df.select_dtypes(include=np.number).columns:
        mean = df[col].mean()
        std = df[col].std()
        df[col] = np.clip(df[col], mean - 3 * std, mean + 3 * std)

    # Feature transformation (StandardScaler for numerical)
    from sklearn.preprocessing import StandardScaler
    scaler = StandardScaler()
    numerical_cols = df.select_dtypes(include=np.number).columns
    df[numerical_cols] = scaler.fit_transform(df[numerical_cols])

    # OneHotEncoding for categorical (if any) - not needed in this sample data
    # df = pd.get_dummies(df, columns=['categorical_column'], drop_first=True)

    return df

def load_data():
    """
    Loads and preprocesses the loan application data.

    Returns:
        A Pandas DataFrame containing the preprocessed data.
    """
    df = load_or_generate_sample_data()
    df = preprocess_data(df)
    return df

def prepare_data_for_model(df):
    """
    Prepares the data for the model by separating features and target variable.

    Args:
        df: A Pandas DataFrame containing the preprocessed data.

    Returns:
        A tuple containing the features (X) and the target variable (y).
    """
    X = df.drop('default', axis=1)
    y = df['default']
    return X, y