import tensorflow as tf
import numpy as np
import cv2
import os

INTERPRETER = None
INPUT_DETAILS = None
OUTPUT_DETAILS = None
MOCK_MODE = False

# Labels mapping
LABELS = {0: "CBB", 1: "CBSD", 2: "CGM", 3: "CMD", 4: "Healthy", 5: "Unknown"}

# Global session for PB (Removed as we have TFLite now)
SESS = None

def load_model(model_path="../cassava_model.tflite"):
    global INTERPRETER, INPUT_DETAILS, OUTPUT_DETAILS, MOCK_MODE
    
    # Check parent dir too just in case
    if not os.path.exists(model_path):
        if os.path.exists(model_path.replace("../", "")):
             model_path = model_path.replace("../", "")
    
    if not os.path.exists(model_path):
        print(f"Warning: TFLite model not found at {model_path}. Inference will fail.")
        return

    try:
        INTERPRETER = tf.lite.Interpreter(model_path=model_path)
        INTERPRETER.allocate_tensors()
        
        INPUT_DETAILS = INTERPRETER.get_input_details()
        OUTPUT_DETAILS = INTERPRETER.get_output_details()
        print(f"TFLite Model Loaded Successfully from {model_path}")
        # Disable Mock Mode if it was set
        MOCK_MODE = False
    except Exception as e:
        print(f"Error loading TFLite model: {e}")

def predict(image_path):
    global INTERPRETER, INPUT_DETAILS, OUTPUT_DETAILS, LABELS, MOCK_MODE
    
    # Ensure model is loaded
    if INTERPRETER is None:
        load_model()
    
    if INTERPRETER is None:
         raise Exception("Model failed to load.")

    # Load Image
    img = cv2.imread(image_path)
    if img is None:
         print(f"ERROR: Could not load image from {image_path}")
         raise Exception(f"Failed to load image at {image_path}")

    # DEBUG: Save copy to verify what we are processing
    import time
    timestamp = int(time.time())
    debug_path = f"debug_received_{timestamp}.jpg"
    cv2.imwrite(debug_path, img) # Save BGR for visual inspection works fine
    
    with open("inference_debug.txt", "a") as f:
         f.write(f"\n[{timestamp}] Image Saved: {debug_path} Size: {img.shape}\n")

    # CRITICAL: OpenCV loads BGR, but Model expects RGB. Convert it.
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

    # Heuristic: Check if image is likely a plant (Green dominance) using RGB or HSV
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    lower_green = np.array([35, 40, 40])
    upper_green = np.array([85, 255, 255])
    mask = cv2.inRange(hsv, lower_green, upper_green) # HSV is fine with BGR source converted to HSV
    green_pixels = np.sum(mask > 0)
    total_pixels = img.shape[0] * img.shape[1]
    green_ratio = green_pixels / total_pixels
    
    with open("inference_debug.txt", "a") as f:
         f.write(f"[{timestamp}] Green Ratio: {green_ratio:.4f}\n")
    
    # Threshold: If less than 5% green, it's probably not a leaf
    if green_ratio < 0.05:
        with open("inference_debug.txt", "a") as f:
             f.write(f"[{timestamp}] FILTERED: Not a plant.\n")
        time.sleep(1.0) # UX Delay
        return {
            "label": "Not a Cassava Leaf", 
            "confidence": 1.0, 
            "raw_output": f"Filtered: Green Ratio {green_ratio:.2f}"
        }

    # Resize to model input shape
    input_shape = INPUT_DETAILS[0]['shape']
    target_height = input_shape[1]
    target_width = input_shape[2]
    
    # Use RGB image for model
    img_resized = cv2.resize(img_rgb, (target_width, target_height))
    img_final = np.expand_dims(img_resized, axis=0)

    # Check input type
    input_type = INPUT_DETAILS[0]['dtype']
    if input_type == np.float32:
        # Standardize to [-1, 1]
        img_final = (img_final.astype(np.float32) - 127.5) / 127.5
    elif input_type == np.uint8:
        img_final = img_final.astype(np.uint8)
    
    INTERPRETER.set_tensor(INPUT_DETAILS[0]['index'], img_final)
    INTERPRETER.invoke()
    
    output_data = INTERPRETER.get_tensor(OUTPUT_DETAILS[0]['index'])
    
    prediction_idx = np.argmax(output_data)
    confidence = float(output_data[0][prediction_idx])
    
    # Dequantize if necessary (if model returns 0-255)
    if confidence > 1.0:
        confidence = confidence / 255.0
    
    label = LABELS.get(prediction_idx, "Unknown")
    with open("inference_debug.txt", "a") as f:
         f.write(f"[{timestamp}] Prediction: {label} ({confidence:.2f}) Raw: {output_data}\n")
    
    return {"label": label, "confidence": float(confidence), "raw_output": output_data.tolist()}
