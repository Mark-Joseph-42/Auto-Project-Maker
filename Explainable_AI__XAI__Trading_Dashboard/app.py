# Streamlit code
import streamlit as st
import numpy as np
import pandas as pd
import shap
import lime
import tensorflow as tf
from tensorflow.keras.models import load_model

# Load the trained PPO agent model (replace with your actual model loading)
# Assuming a Keras model for simplicity
try:
    model = load_model('ppo_agent_model.h5')  # Replace with your model path
except OSError:
    print("Error: PPO agent model not found.  Ensure 'ppo_agent_model.h5' exists.")
    model = None  # Handle the case where the model isn't found

def explain_action(state, action, model):
    """
    Explains the agent's action given a state using SHAP and LIME.

    Args:
        state (np.ndarray): The input state to the agent.
        action (int): The action taken by the agent.
        model (tf.keras.Model): The trained PPO agent model.

    Returns:
        tuple: A tuple containing SHAP values and LIME explanation.  Returns (None, None) if model is not loaded.
    """
    if model is None:
        print("Model not loaded. Cannot explain action.")
        return None, None

    # SHAP Explanation
    explainer = shap.DeepExplainer(model, state)
    shap_values = explainer.shap_values(state)

    # LIME Explanation
    lime_explainer = lime.lime_tabular.LimeTabularExplainer(
        training_data=np.random.rand(100, state.shape[1]),  # Replace with actual training data
        feature_names=[f"Feature {i}" for i in range(state.shape[1])],
        class_names=["Action 0", "Action 1"], # Adjust based on your action space
        mode='classification'
    )

    lime_explanation = lime_explainer.explain_instance(
        data_row=state,
        predict_fn=model.predict,
        num_features=state.shape[1]
    )

    return shap_values, lime_explanation


st.title("Explainable AI Trading Dashboard")

# Sidebar for user input and controls
with st.sidebar:
    st.header("Input Parameters")

    # Example State Input (replace with actual data source)
    state_shape = (1, 10)  # Example state shape
    state = np.random.rand(*state_shape)
    state_df = pd.DataFrame(state)

    # Action Input
    action = st.selectbox("Select Action", [0, 1])  # Assuming binary action space

    st.header("Column Mapping")
    # Column mapping UI
    column_mapping = {}
    for i in range(state_shape[1]):
        column_name = st.text_input(f"Feature {i}", f"Feature {i}")
        column_mapping[i] = column_name

    # Rename DataFrame columns based on mapping
    if column_mapping:
        state_df.columns = [column_mapping[i] for i in range(state_shape[1])]

    st.header("How to Get Started")
    with st.expander("Instructions"):
        st.write(
            """
            1.  **Load Model:** Ensure 'ppo_agent_model.h5' is in the same directory or update the path.
            2.  **Input State:** Provide a valid state vector.
            3.  **Select Action:** Choose the action taken by the agent.
            4.  **Column Mapping:** Map the features to meaningful names.
            5.  **Explore Explanations:** View SHAP and LIME explanations to understand the agent's decision-making process.
            """
        )

# Main content area
st.subheader("Input State")
st.dataframe(state_df)

if model:
    st.subheader("Explanations")

    # Explain the action
    shap_values, lime_explanation = explain_action(state, action, model)

    if shap_values is not None:
        st.subheader("SHAP Values")
        st.write(shap_values)

    if lime_explanation is not None:
        st.subheader("LIME Explanation")
        st.write(lime_explanation.as_list())
else:
    st.warning("Model not loaded. Please ensure 'ppo_agent_model.h5' exists and is accessible.")