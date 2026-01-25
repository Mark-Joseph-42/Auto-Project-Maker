# Streamlit code
import streamlit as st
import pandas as pd
import numpy as np
import json

try:
    from engine import predict_risk, explain_prediction, create_demo_model
    from data_loader import load_or_generate_sample_data
except ImportError as e:
    st.warning(f"Backend modules not found. Running in demo mode. Error: {e}")
    create_demo_model = lambda: None  # Dummy function
    predict_risk = lambda model, data: [0] * len(data)  # Dummy function
    explain_prediction = lambda model, data: [0] * len(data) # Dummy function
    load_or_generate_sample_data = lambda: pd.DataFrame({'loan_amount': [10000], 'credit_score': [700], 'income': [50000], 'debt_to_income_ratio': [0.3], 'loan_term': [36], 'default': [0]}) # Dummy function


def main():
    st.title("Explainable Credit Risk Assessment")

    # --- Demo/Production Mode Indicator ---
    try:
        model = create_demo_model()
        data = load_or_generate_sample_data()
        mode = "Production"
    except Exception as e:
        st.warning("Running in Demo Mode. Backend unavailable.")
        model = None
        data = None
        mode = "Demo"

    st.sidebar.markdown(f"**Mode:** {mode}")

    # --- How to Get Started ---
    with st.sidebar.expander("How to Get Started"):
        st.write(
            """
            1.  Enter loan application data in the form below.
            2.  Click 'Assess Risk'.
            3.  Review the risk score, loan decision, and explanation.
            """
        )

    # --- Column Mapping UI ---
    with st.sidebar.expander("Column Mapping"):
        st.write("Map your data columns to the expected input features.")
        column_mapping = {
            "loan_amount": "Loan Amount",
            "credit_score": "Credit Score",
            "income": "Income",
            "debt_to_income_ratio": "Debt-to-Income Ratio",
            "loan_term": "Loan Term (months)",
        }
        st.write(json.dumps(column_mapping, indent=4))

    # --- Input Form ---
    st.header("Loan Application Data")
    loan_amount = st.number_input("Loan Amount", min_value=1000, max_value=100000, value=10000)
    credit_score = st.number_input("Credit Score", min_value=300, max_value=850, value=700)
    income = st.number_input("Income", min_value=20000, max_value=150000, value=50000)
    debt_to_income_ratio = st.number_input("Debt-to-Income Ratio", min_value=0.0, max_value=1.0, value=0.3)
    loan_term = st.number_input("Loan Term (months)", min_value=12, max_value=60, value=36)

    input_data = [[loan_amount, credit_score, income, debt_to_income_ratio, loan_term]]

    # --- Assess Risk Button ---
    if st.button("Assess Risk"):
        if model is None:
            st.warning("Model not available. Showing demo prediction.")
            prediction = [0]
        else:
            try:
                prediction = predict_risk(model, input_data)
                prediction = prediction if isinstance(prediction, (list, np.ndarray)) else [prediction]
            except Exception as e:
                st.error(f"Error during prediction: {e}")
                prediction = [0]

        risk_score = prediction[0]

        # --- Risk Categorization ---
        if risk_score == 0:
            risk_category = "Low"
            loan_decision = "Approve"
        elif risk_score == 1:
            risk_category = "High"
            loan_decision = "Reject"
        else:
            risk_category = "Moderate"
            loan_decision = "Review"

        # --- Display Results ---
        st.header("Risk Assessment Results")
        st.write(f"Risk Score: {risk_score}")
        st.write(f"Risk Category: {risk_category}")
        st.write(f"Loan Decision: {loan_decision}")

        # --- Explanation ---
        if model is None:
            st.warning("Explanation not available in demo mode.")
        else:
            try:
                explanation = explain_prediction(model, input_data)
                explanation = explanation if isinstance(explanation, (list, np.ndarray)) else [explanation]
                st.write("Explanation (SHAP Values):")
                st.write(explanation)
            except Exception as e:
                st.error(f"Error during explanation: {e}")

if __name__ == "__main__":
    main()