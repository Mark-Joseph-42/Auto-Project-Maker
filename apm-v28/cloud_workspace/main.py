# Application entry point
import streamlit as st
import pandas as pd
import numpy as np
from engine import preprocess_data, train_model, assess_risk, generate_report
import json
import os

# Configuration file
CONFIG_FILE = "config.json"
MODEL_FILE = "models/lightgbm_model.pkl"
SHAP_FILE = "models/shap_explainer.pkl"

def load_config(config_file):
    try:
        with open(config_file, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        st.warning("Config file not found. Using default configuration.")
        return {
            "low_risk_threshold": 0.3,
            "moderate_risk_threshold": 0.7,
            "risk_categories": ["Low", "Moderate", "High"]
        }

def load_model(model_file):
    try:
        import joblib
        return joblib.load(model_file)
    except FileNotFoundError:
        st.warning("Model file not found. Running in demo mode with a placeholder model.")
        return None
    except Exception as e:
        st.error(f"Error loading model: {e}. Running in demo mode.")
        return None

def load_shap_explainer(shap_file):
    try:
        import joblib
        return joblib.load(shap_file)
    except FileNotFoundError:
        st.warning("SHAP explainer file not found. Explainability will be limited in demo mode.")
        return None
    except Exception as e:
        st.error(f"Error loading SHAP explainer: {e}. Explainability will be limited.")
        return None

def main():
    st.title("Explainable Credit Risk Assessment")

    config = load_config(CONFIG_FILE)
    model = load_model(MODEL_FILE)
    shap_explainer = load_shap_explainer(SHAP_FILE)

    # Demo mode fallback
    if model is None or shap_explainer is None:
        st.info("Running in demo mode. Using synthetic data and a placeholder model.")
        # Create some synthetic data
        data = {
            'loan_amount': [10000, 20000, 5000, 30000],
            'credit_score': [700, 650, 750, 600],
            'income': [50000, 60000, 70000, 40000]
        }
        df = pd.DataFrame(data)
    else:
        # Input data (replace with file upload or database connection)
        st.subheader("Input Applicant Data")
        loan_amount = st.number_input("Loan Amount", value=10000)
        credit_score = st.number_input("Credit Score", value=700)
        income = st.number_input("Income", value=50000)

        data = {'loan_amount': [loan_amount], 'credit_score': [credit_score], 'income': [income]}
        df = pd.DataFrame(data)

    # Data Preprocessing
    try:
        preprocessed_data = preprocess_data(df)
    except Exception as e:
        st.error(f"Error during data preprocessing: {e}")
        return

    # Risk Assessment
    if model:
        risk_score, risk_category = assess_risk(preprocessed_data, model, config)
        st.subheader("Risk Assessment")
        st.write(f"Risk Score: {risk_score:.2f}")
        st.write(f"Risk Category: {risk_category}")

        # Loan Decision
        if risk_category == "Low":
            loan_decision = "Approve"
        elif risk_category == "Moderate":
            loan_decision = "Review"
        else:
            loan_decision = "Reject"
        st.write(f"Loan Decision: {loan_decision}")

        # Explainability
        if shap_explainer:
            try:
                report = generate_report(preprocessed_data, model, shap_explainer)
                st.subheader("Explanation")
                st.write(report)
            except Exception as e:
                st.error(f"Error generating report: {e}")
        else:
            st.warning("Explainability is limited in demo mode.")
    else:
        st.write("Risk assessment and explainability are unavailable in demo mode.")

if __name__ == "__main__":
    main()