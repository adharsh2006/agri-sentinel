import cv2
import numpy as np
import inference
import time

def create_dummy_image(color, filename):
    # Create 224x224 image
    img = np.zeros((224, 224, 3), dtype=np.uint8)
    img[:] = color # BGR
    cv2.imwrite(filename, img)
    return filename

print("--- TESTING INFERENCE LOGIC ---")

# 1. Create a "Car" image (Red/Blue, no green)
print("\n1. Testing 'Car' (Red Image)...")
car_img = create_dummy_image((0, 0, 255), "temp_car.jpg") # Red
try:
    start = time.time()
    result = inference.predict(car_img)
    duration = time.time() - start
    print(f"Result: {result}")
    print(f"Time Taken: {duration:.4f}s")
except Exception as e:
    print(f"Error: {e}")

# 2. Create a "Plant" image (Green)
print("\n2. Testing 'Plant' (Green Image)...")
plant_img = create_dummy_image((0, 255, 0), "temp_plant.jpg") # Green
try:
    start = time.time()
    result = inference.predict(plant_img)
    duration = time.time() - start
    print(f"Result: {result}")
    print(f"Time Taken: {duration:.4f}s")
except Exception as e:
    print(f"Error: {e}")
