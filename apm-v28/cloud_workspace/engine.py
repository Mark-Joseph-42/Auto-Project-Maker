# Python code
import numpy as np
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
        feature_names=[f"feature_{i}" for i in range(state.shape[1])],
        class_names=["Action " + str(i) for i in range(model.output_shape[1])],
        mode='classification'
    )

    lime_explanation = lime_explainer.explain_instance(
        data_row=state,
        predict_fn=model.predict,
        num_features=state.shape[1]
    )

    return shap_values, lime_explanation


def get_feature_importance(state, model):
    """
    Calculates feature importance using SHAP values.

    Args:
        state (np.ndarray): The input state.
        model (tf.keras.Model): The trained PPO agent model.

    Returns:
        np.ndarray: Feature importance values. Returns None if model is not loaded.
    """
    if model is None:
        print("Model not loaded. Cannot calculate feature importance.")
        return None

    explainer = shap.DeepExplainer(model, state)
    shap_values = explainer.shap_values(state)
    return np.mean(np.abs(shap_values), axis=0)  # Average absolute SHAP values


def predict_action(state, model):
    """
    Predicts the action given a state.

    Args:
        state (np.ndarray): The input state.
        model (tf.keras.Model): The trained PPO agent model.

    Returns:
        int: The predicted action. Returns None if model is not loaded.
    """
    if model is None:
        print("Model not loaded. Cannot predict action.")
        return None
    
    prediction = model.predict(np.expand_dims(state, axis=0))
    return np.argmax(prediction)


"""
EXPORTS:
    - explain_action(state, action, model)
    - get_feature_importance(state, model)
    - predict_action(state, model)
"""