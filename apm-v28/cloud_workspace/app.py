# Streamlit code
import streamlit as st
import numpy as np
import pandas as pd
import cv2

try:
    from engine import process_image, create_demo_model
    from data_loader import load_or_generate_sample_data, preprocess_data
except ImportError as e:
    st.warning(f"Failed to import backend modules: {e}. Running in demo mode.")
    create_demo_model = lambda: type('DemoModel', (object,), {'predict': lambda x: [0.5]})()
    process_image = lambda image, model: image  # Return original image in demo mode
    load_or_generate_sample_data = lambda filepath: pd.DataFrame({'feature1': [1, 2, 3], 'feature2': [4, 5, 6], 'label': [0, 1, 0]})
    preprocess_data = lambda data: data


def main():
    st.title("PrivacyGuard")

    # Sidebar for settings
    with st.sidebar:
        st.header("Settings")
        demo_mode = st.checkbox("Enable Demo Mode", value=False)
        st.markdown("## Column Mapping")
        # Column mapping UI
        feature1_col = st.selectbox("Feature 1 Column", options=load_or_generate_sample_data().columns)
        feature2_col = st.selectbox("Feature 2 Column", options=load_or_generate_sample_data().columns)
        label_col = st.selectbox("Label Column", options=load_or_generate_sample_data().columns)

    # "How to get started" expander
    with st.expander("How to get started"):
        st.write(
            """
            1. Upload a video file or connect to a webcam.
            2. The system will detect sensitive information (faces, text, etc.).
            3. Detected regions will be obfuscated (blurred or masked).
            4. The processed video will be displayed.
            """
        )

    # Data loading and preprocessing
    try:
        data = load_or_generate_sample_data()
        preprocessed_data = preprocess_data(data)
        st.write("Sample Data:")
        st.dataframe(preprocessed_data)
    except Exception as e:
        st.warning(f"Failed to load or preprocess data: {e}. Using sample data.")
        preprocessed_data = pd.DataFrame({'feature1': [1, 2, 3], 'feature2': [4, 5, 6], 'label': [0, 1, 0]})
        st.write("Sample Data:")
        st.dataframe(preprocessed_data)

    # Video input
    video_file = st.file_uploader("Upload a video", type=["mp4", "avi", "mov"])

    if video_file is not None:
        try:
            # Read the video
            cap = cv2.VideoCapture(video_file.name)
            if not cap.isOpened():
                st.error("Error opening video file.")
                return

            # Get video properties
            frame_width = int(cap.get(3))
            frame_height = int(cap.get(4))

            # Create a placeholder for the video
            video_placeholder = st.empty()

            # Initialize the model
            if not demo_mode:
                model = create_demo_model()
            else:
                st.info("Running in demo mode. No actual object detection is performed.")
                model = create_demo_model()

            while True:
                ret, frame = cap.read()
                if not ret:
                    break

                # Process the frame
                processed_frame = process_image(frame, model)

                # Display the processed frame
                video_placeholder.image(processed_frame, channels="BGR")

            cap.release()

        except Exception as e:
            st.error(f"Error processing video: {e}")
    else:
        st.info("Please upload a video file.")


if __name__ == "__main__":
    main()