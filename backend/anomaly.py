from sklearn.ensemble import IsolationForest
import numpy as np
import joblib
import os

MODEL_PATH = "isolation_forest.pkl"
clf = None

def train_initial_model():
    global clf
    # Synthetic normal data for initial training (Gas, Moisture, Temp)
    # Gas: 10-30 (Clean Air), Moisture: 40-60%, Temp: 25-35C
    # WE TRAIN ON "CLEAN" STATE
    X_train = np.random.normal(loc=[20, 50, 28], scale=[5, 5, 3], size=(100, 3))
    
    clf = IsolationForest(contamination=0.1, random_state=42)
    clf.fit(X_train)
    print("Isolation Forest trained on CLEAN data.")

def check_anomaly(data_point):
    global clf
    if clf is None:
        train_initial_model()
    
    # data_point = [gas, moisture, temp]
    score = clf.decision_function([data_point])[0]
    
    # -1 is anomaly, 1 is normal
    is_anomaly = score < 0
    
    # *** CRITICAL OVERRIDES ***
    # 1. Hard Trigger: If Gas > 100, ALWAYS trigger
    if data_point[0] > 100:
        is_anomaly = True
        
    # 2. Safeguard: If Gas < 100, NEVER trigger (Noise filtering)
    if data_point[0] < 100:
        is_anomaly = False
        
    return is_anomaly, float(score)
