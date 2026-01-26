# Project Documentation with Data Requirements

## PrivacyGuard - Real-time Privacy Protection

This project implements a real-time privacy protection system that detects and obfuscates sensitive information in video streams.  It leverages deep learning models for object detection (faces, text, license plates) and applies blurring or masking to protect privacy.

### Project Structure

*   `main.py`: The main entry point of the application.
*   `engine.py`: Contains the core logic for video processing, object detection, and obfuscation.
*   `settings.py`:  Configuration settings for the application (model paths, sensitivity levels, etc.).
*   `models/`: Directory to store pre-trained models (face detection, text detection, etc.).  If models are not found, the application will run in demo mode using synthetic data.

### Data Requirements

The following pre-trained models are required for optimal performance:

*   **Face Detection Model:**  SSD with MobileNet backbone or MTCNN.  (e.g., `models/face_detection_model.pb`)
*   **Text Detection Model:** EAST Text Detector. (e.g., `models/east_text_detector.pb`)
*   **Tesseract OCR:**  Tesseract OCR engine must be installed on the system.

**Note:** If these models are not available, the application will fall back to demo mode, using synthetic data for demonstration purposes.  Performance will be significantly reduced in demo mode.

### Running the Application

1.  Install the required dependencies: `pip install -r requirements.txt`
2.  Download the pre-trained models and place them in the `models/` directory.
3.  Run the application: `streamlit run main.py`