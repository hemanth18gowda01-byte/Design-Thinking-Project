"""
IoT Device Simulator - Simulates smartwatch/health device data
Perfect for college projects - No hardware needed!
"""

import requests
import random
import time
import json
from datetime import datetime

# ==================== CONFIGURATION ====================

API_URL = "http://localhost:8000/api/iot"
PATIENT_ID = 1  # Change this to your patient ID
DEVICE_ID = "smartwatch_001"
DEVICE_TYPE = "smartwatch"

# Simulate realistic health values
NORMAL_HEART_RATE = (60, 100)  # BPM
NORMAL_SPO2 = (95, 100)  # %
NORMAL_TEMPERATURE = (36.5, 37.5)  # °C

# ==================== DEVICE SIMULATOR CLASS ====================

class IoTDeviceSimulator:
    """Simulates an IoT health device"""
    
    def __init__(self, patient_id, device_id, device_type):
        self.patient_id = patient_id
        self.device_id = device_id
        self.device_type = device_type
        self.is_connected = False
        
    def register_device(self):
        """Register device with backend"""
        try:
            payload = {
                "patient_id": self.patient_id,
                "device_id": self.device_id,
                "device_type": self.device_type
            }
            
            response = requests.post(
                f"{API_URL}/device/register",
                json=payload,
                timeout=5
            )
            
            if response.status_code == 200:
                print(f"✅ Device registered: {self.device_id}")
                self.is_connected = True
                return True
            else:
                print(f"❌ Registration failed: {response.text}")
                return False
                
        except requests.exceptions.ConnectionError:
            print("❌ Error: Cannot connect to backend. Is it running?")
            print("   Start backend with: python -m app.main")
            return False
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            return False
    
    def send_health_data(self):
        """Send simulated health data to backend"""
        try:
            # Generate realistic random data
            heart_rate = random.randint(*NORMAL_HEART_RATE)
            spo2 = random.randint(*NORMAL_SPO2)
            temperature = round(random.uniform(*NORMAL_TEMPERATURE), 1)
            
            # Occasionally simulate abnormal conditions (for testing alerts)
            if random.random() < 0.05:  # 5% chance
                heart_rate = random.choice([40, 45, 50, 140, 150, 160])  # Abnormal
                print(f"⚠️  Simulating abnormal heart rate: {heart_rate} BPM")
            
            payload = {
                "patient_id": self.patient_id,
                "device_id": self.device_id,
                "heart_rate": heart_rate,
                "spo2": spo2,
                "temperature": temperature,
                "ecg_data": None,
                "fall_detected": False,
                "motion_detected": True
            }
            
            response = requests.post(
                f"{API_URL}/data/collect",
                json=payload,
                timeout=5
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ [{datetime.now().strftime('%H:%M:%S')}] Data sent:")
                print(f"   Heart Rate: {heart_rate} BPM")
                print(f"   SpO2: {spo2}%")
                print(f"   Temperature: {temperature}°C")
                
                # Check if alerts were generated
                if 'alerts' in result and result['alerts']:
                    print(f"🚨 ALERT: {result['alerts']}")
                    
            else:
                print(f"⚠️  Status: {response.status_code} - {response.text}")
                
        except Exception as e:
            print(f"❌ Error sending data: {str(e)}")
    
    def run_continuous(self, interval_seconds=30):
        """Run continuous data collection"""
        print(f"\n🏥 IoT Device Simulator Started")
        print(f"   Device: {self.device_id}")
        print(f"   Patient ID: {self.patient_id}")
        print(f"   Sending data every {interval_seconds} seconds")
        print(f"   Press Ctrl+C to stop\n")
        
        if not self.register_device():
            return
        
        try:
            iteration = 1
            while True:
                print(f"\n--- Iteration {iteration} ---")
                self.send_health_data()
                time.sleep(interval_seconds)
                iteration += 1
                
        except KeyboardInterrupt:
            print("\n\n🛑 Simulator stopped by user")
            self.unregister_device()
    
    def unregister_device(self):
        """Unregister device from backend"""
        try:
            response = requests.post(
                f"{API_URL}/device/unregister",
                json={"patient_id": self.patient_id},
                timeout=5
            )
            if response.status_code == 200:
                print("✅ Device unregistered")
                self.is_connected = False
        except Exception as e:
            print(f"Error unregistering: {str(e)}")

# ==================== STRESS TEST (Simulate Abnormal Conditions) ====================

class StressTestSimulator(IoTDeviceSimulator):
    """Simulate emergency scenarios"""
    
    def send_emergency_data(self):
        """Simulate emergency condition"""
        print("\n🚨 SIMULATING EMERGENCY CONDITION")
        
        payload = {
            "patient_id": self.patient_id,
            "device_id": self.device_id,
            "heart_rate": random.choice([150, 160, 180, 200]),  # Dangerously high
            "spo2": random.choice([85, 88, 90]),  # Low oxygen
            "temperature": 38.5,  # High fever
            "fall_detected": True,
            "motion_detected": False
        }
        
        response = requests.post(
            f"{API_URL}/data/collect",
            json=payload,
            timeout=5
        )
        
        if response.status_code == 200:
            print(f"✅ Emergency data sent to backend")
            print(f"   Heart Rate: {payload['heart_rate']} BPM ⚠️")
            print(f"   SpO2: {payload['spo2']}% ⚠️")
            print(f"   Fall Detected: {payload['fall_detected']} ⚠️")

# ==================== MAIN USAGE ====================

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="IoT Device Simulator")
    parser.add_argument("--mode", choices=["normal", "emergency"], default="normal",
                       help="Simulation mode: normal or emergency")
    parser.add_argument("--interval", type=int, default=30,
                       help="Interval between data sends (seconds)")
    parser.add_argument("--patient-id", type=int, default=1,
                       help="Patient ID")
    
    args = parser.parse_args()
    
    # Create simulator
    simulator = IoTDeviceSimulator(
        patient_id=args.patient_id,
        device_id=DEVICE_ID,
        device_type=DEVICE_TYPE
    )
    
    if args.mode == "emergency":
        # Register and send emergency data
        if simulator.register_device():
            simulator.send_emergency_data()
            time.sleep(2)
            simulator.unregister_device()
    else:
        # Run normal continuous simulation
        simulator.run_continuous(interval_seconds=args.interval)
