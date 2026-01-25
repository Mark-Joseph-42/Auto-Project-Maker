# Python code
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

def create_demo_model():
    """
    Creates a dummy RandomForestClassifier model for demonstration purposes.
    """
    model = RandomForestClassifier(n_estimators=10, random_state=42)
    # Generate some synthetic data for training
    X = np.random.rand(100, 5)
    y = np.random.randint(0, 2, 100)
    model.fit(X, y)
    return model

def predict_risk(model, data):
    """
    Predicts the risk score for a given set of loan application data.

    Args:
        model: Trained machine learning model.
        data: A list of lists or a NumPy array representing the loan application data.

    Returns:
        A list of risk scores (0 or 1) for each application.
    """
    return model.predict(data).tolist()

def explain_prediction(model, data):
    """
    Provides a simple explanation for the prediction.  In a real system, this would use SHAP values.

    Args:
        model: Trained machine learning model.
        data: A list of lists or a NumPy array representing the loan application data.

    Returns:
        A list of feature importances for each prediction.
    """
    return model.feature_importances_.tolist()

def categorize_risk(risk_scores, thresholds=(0.3, 0.7)):
    """
    Categorizes risk scores into Low, Moderate, or High-Risk.

    Args:
        risk_scores: A list of risk scores.
        thresholds: A tuple containing the thresholds for Moderate and High-Risk.

    Returns:
        A list of risk categories (Low, Moderate, High) for each application.
    """
    risk_categories = []
    for score in risk_scores:
        if score <= thresholds[0]:
            risk_categories.append("Low")
        elif score <= thresholds[1]:
            risk_categories.append("Moderate")
        else:
            risk_categories.append("High")
    return risk_categories

def make_loan_decision(risk_categories):
    """
    Makes a loan decision based on the risk category.

    Args:
        risk_categories: A list of risk categories.

    Returns:
        A list of loan decisions (Approve, Review, Reject) for each application.
    """
    loan_decisions = []
    for category in risk_categories:
        if category == "Low":
            loan_decisions.append("Approve")
        elif category == "Moderate":
            loan_decisions.append("Review")
        else:
            loan_decisions.append("Reject")
    return loan_decisions

"""
EXPORTS:
- predict_risk
- explain_prediction
- categorize_risk
- make_loan_decision
- create_demo_model
"""