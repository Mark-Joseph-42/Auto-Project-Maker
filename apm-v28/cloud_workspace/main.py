# Application entry point
import streamlit as st
import cv2
import engine
import settings

def main():
    st.title("PrivacyGuard - Real-time Privacy Protection")

    # Initialize engine with settings
    try:
        privacy_engine = engine.PrivacyEngine(
            face_model_path=settings.FACE_MODEL_PATH,
            text_model_path=settings.TEXT_MODEL_PATH,
            use_gpu=settings.USE_GPU
        )
    except FileNotFoundError as e:
        st.warning(f"Model file not found: {e}. Running in demo mode.")
        privacy_engine = engine.PrivacyEngine(demo_mode=True)  # Initialize in demo mode

    # Video source selection
    source = st.selectbox("Select Video Source", ["Webcam", "File Upload"])

    if source == "Webcam":
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            st.error("Could not open webcam.")
            return
    elif source == "File Upload":
        uploaded_file = st.file_uploader("Upload a video file", type=["mp4", "avi", "mov"])
        if uploaded_file is not None:
            cap = cv2.VideoCapture(uploaded_file.name)
            if not cap.isOpened():
                st.error("Could not open uploaded video file.")
                return
        else:
            st.info("Please upload a video file.")
            return
    else:
        st.error("Invalid video source selected.")
        return

    # Processing loop
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        # Process the frame
        processed_frame = privacy_engine.process_frame(frame)

        # Display the processed frame
        st.image(processed_frame, channels="BGR")

    cap.release()

if __name__ == "__main__":
    main()