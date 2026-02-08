import tensorflow as tf
import os

def convert_model(model_path, output_file):
    print(f"Attempting conversion for: {model_path}")
    
    if not os.path.exists(model_path):
        print("Error: File not found.")
        return

    # Try 1: SavedModel Directory (Input is dir)
    try:
        print("--- Attempt 1: Loading as SavedModel (Directory) ---")
        converter = tf.lite.TFLiteConverter.from_saved_model(os.path.dirname(model_path))
        converter.optimizations = [tf.lite.Optimize.DEFAULT]
        tflite_model = converter.convert()
        save_tflite(tflite_model, output_file)
        return
    except Exception as e:
        print(f"SavedModel conversion failed: {e}")

    # Try 2: Frozen Graph (Input is .pb file)
    try:
        print("--- Attempt 2: Loading as Frozen Graph (v1 API) ---")
        # We need input/output arrays. Since we don't know them, we can inspect or guess.
        # But usually standard image models have 'input' and 'output' or 'input_1', 'dense_X/Softmax'
        # Without this, from_frozen_graph is hard. 
        # Let's try to parse graph first to find likely nodes.
        
        # NOTE: This part is brittle without knowing node names. 
        # We will try a different approach: generic conversion if possible or specific to known architectures.
        # For now, let's try reading it as a pure graph def
        pass
    except Exception as e:
        print(f"Frozen Graph setup failed: {e}")

    print("Error: Could not convert model. Please ensure it is a valid SavedModel or Frozen Graph.")

def save_tflite(content, path):
    with open(path, 'wb') as f:
        f.write(content)
    print(f"Success: Saved to {path}")

if __name__ == "__main__":
    MODEL_PATH = "saved_model.pb"
    OUTPUT_FILE = "cassava_model.tflite"
    convert_model(MODEL_PATH, OUTPUT_FILE)
