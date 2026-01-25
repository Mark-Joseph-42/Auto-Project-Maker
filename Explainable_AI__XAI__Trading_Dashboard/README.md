# XAI Trading Dashboard

## Project Overview

This project aims to build an Explainable AI (XAI) Trading Dashboard that visualizes and explains the decision-making process of a Reinforcement Learning (RL) agent trained for financial trading. The agent utilizes a Proximal Policy Optimization (PPO) algorithm.  The dashboard will provide insights into *why* the agent makes specific trading decisions, enhancing trust and understanding.

## Data Requirements

*   **Trading Data:** Historical candlestick data (Open, High, Low, Close, Volume) for the target asset.  Data should be in a format easily readable by Pandas (e.g., CSV, Parquet).  Minimum 1 year of daily data is recommended for initial testing.
*   **RL Agent Signals:**  The PPO agent must output the following signals at each time step:
    *   **State:** The current market state representation used by the agent.
    *   **Action:** The trading action taken by the agent (e.g., buy, sell, hold).
    *   **Reward:** The reward received by the agent for the action.
*   **Agent Model:** The trained PPO agent model (TensorFlow or PyTorch format).

## Project Structure

See `project_structure.json` for a detailed breakdown of the project's file organization.

## Getting Started

1.  Install dependencies: `pip install -r requirements.txt`
2.  Configure settings (see `settings.py` - to be created).
3.  Run the application: `python main.py`
4.  Access the dashboard in your web browser (default: http://127.0.0.1:5000/).

## Technologies Used

*   Python
*   TensorFlow/PyTorch
*   SHAP/LIME
*   Flask
*   React
*   Matplotlib/Plotly
*   Pandas
*   NumPy
*   Scikit-learn