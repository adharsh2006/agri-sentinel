#include <DHT.h>

// --- PIN CONFIGURATION ---
#define DHTPIN 4       
#define DHTTYPE DHT11
#define MQPIN 34       

DHT dht(DHTPIN, DHTTYPE);

// --- MQ-7 VARIABLES ---
float RL = 10000.0;    
float R0 = 10000.0;    
float VCC = 3.3;       
float m = -0.77;       
float b = 1.53;        

float readRs() {
  int adc = analogRead(MQPIN);
  float v = (adc / 4095.0) * VCC;
  if (v <= 0.01) v = 0.01; 
  float rs = RL * (VCC - v) / v;
  return rs;
}

void calibrate() {
  // Serial.println("Calibrating...");
  float sum = 0;
  for (int i = 0; i < 20; i++) {
    sum += readRs();
    delay(100);
  }
  float rs_air = sum / 20.0;
  R0 = rs_air / 3.6; 
}

void setup() {
  Serial.begin(115200);
  delay(1000);
  
  analogReadResolution(12); 
  dht.begin();
  
  // No WiFi Blocking here!
  calibrate();
  Serial.println("DEBUG: System Started in USB Mode");
}

void loop() {
  float hum = dht.readHumidity();
  float temp = dht.readTemperature();

  if (isnan(hum)) hum = 0;
  if (isnan(temp)) temp = 0;

  float rs = readRs();
  float ratio = rs / R0;
  float logppm = m * log10(ratio);
  float ppm = pow(10, logppm + b);

  // --- SERIAL OUTPUT (machine readable) ---
  // Format: {"temp":25.5,"hum":60.2,"ppm":12.5,"node_id":"Sentinel-USB"}
  
  Serial.print("{\"temp\":");
  Serial.print(temp);
  Serial.print(",\"hum\":");
  Serial.print(hum);
  Serial.print(",\"ppm\":");
  Serial.print(ppm);
  Serial.println(",\"node_id\":\"Sentinel-USB\"}");

  delay(2000); // Update every 2 seconds
}
