# Project Documentation with Data Requirements

## Explainable Credit Risk Assessment System

This project implements a credit risk assessment system with a focus on explainability.  It leverages machine learning models and SHAP values to provide insights into the factors driving loan decisions.

### Data Requirements

The system requires the following data sources:

*   **Application data:** Applicant details, loan amount, loan purpose, etc. (CSV, JSON, Database)
*   **Bureau reports:** Credit history, credit score, public records. (CSV, JSON, Database)
*   **External reports:** Income verification, employment history. (CSV, JSON, Database)
*   **Previous loan payment history:**  Historical loan performance data. (CSV, JSON, Database)
*   **Credit card history:** Credit card usage and payment behavior. (CSV, JSON, Database)

These data sources should ideally contain a unique applicant ID to facilitate merging.

### Project Structure

*   `main.py`: Main entry point of the application.
*   `engine.py`: Contains the core logic for data preprocessing, model training, and risk assessment.
*   `models/`: Directory to store trained models (LightGBM, XGBoost, Random Forest).
*   `data/`: Directory for sample data (optional).
*   `reports/`: Directory to store generated reports.
*   `config.json`: Configuration file for settings like risk thresholds.

### Running the Application

1.  Install dependencies: `pip install -r requirements.txt`
2.  Run the application: `streamlit run main.py`