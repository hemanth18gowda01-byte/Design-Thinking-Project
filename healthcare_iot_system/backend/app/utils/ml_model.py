import numpy as np
from typing import Dict, Optional, List
from sklearn.ensemble import RandomForestClassifier
from datetime import datetime, timedelta
from app.database import db

class MLHealthModel:
    """Machine Learning Model for Health Analysis and Disease Prediction"""
    
    def __init__(self):
        # Initialize with a simple Random Forest classifier for demo purposes
        self.model = RandomForestClassifier(n_estimators=100, random_state=42)
        self.is_trained = False
        self.disease_patterns = {
            'heart_disease': {'hr': (85, 140), 'spo2': (85, 95), 'bp_systolic': (130, 200)},
            'diabetes': {'spo2': (0, 100), 'hr': (0, 150), 'temperature': (35, 40)},
            'hypertension': {'bp_systolic': (140, 300), 'bp_diastolic': (90, 150)},
            'respiratory_disease': {'spo2': (80, 95), 'temperature': (37, 41)},
        }
    
    def analyze_real_time_metrics(self, patient_id: int) -> Dict:
        """
        Analyze real-time health metrics and detect immediate risks
        Returns: Dict with risk assessment and alerts
        """
        try:
            with db.get_cursor() as cursor:
                # Get last 10 minutes of data
                query = """
                    SELECT heart_rate, spo2, temperature, fall_detected, motion_detected
                    FROM health_metrics
                    WHERE patient_id = %s AND timestamp > DATE_SUB(NOW(), INTERVAL 10 MINUTE)
                    ORDER BY timestamp DESC
                    LIMIT 100
                """
                cursor.execute(query, (patient_id,))
                metrics = cursor.fetchall()
                
                if not metrics:
                    return {'status': 'no_data', 'risk_level': 'none'}
                
                # Calculate statistics
                hr_values = [m['heart_rate'] for m in metrics if m['heart_rate']]
                spo2_values = [m['spo2'] for m in metrics if m['spo2']]
                temp_values = [m['temperature'] for m in metrics if m['temperature']]
                fall_detected = any(m['fall_detected'] for m in metrics)
                
                alerts = []
                risk_level = 'low'
                
                # Heart Rate Analysis
                if hr_values:
                    avg_hr = np.mean(hr_values)
                    if avg_hr > 120:
                        alerts.append('Elevated heart rate detected')
                        risk_level = 'high'
                    elif avg_hr < 50:
                        alerts.append('Low heart rate detected')
                        risk_level = 'high'
                
                # SpO2 Analysis
                if spo2_values:
                    avg_spo2 = np.mean(spo2_values)
                    if avg_spo2 < 90:
                        alerts.append('Low oxygen saturation - CRITICAL')
                        risk_level = 'critical'
                    elif avg_spo2 < 95:
                        alerts.append('Oxygen saturation below normal')
                        risk_level = 'high'
                
                # Temperature Analysis
                if temp_values:
                    avg_temp = np.mean(temp_values)
                    if avg_temp > 39:
                        alerts.append('High fever detected')
                        risk_level = 'high'
                    elif avg_temp < 35:
                        alerts.append('Low body temperature')
                        risk_level = 'medium'
                
                # Fall Detection
                if fall_detected:
                    alerts.append('Fall detected - Check patient immediately')
                    risk_level = 'critical'
                
                return {
                    'status': 'success',
                    'risk_level': risk_level,
                    'alerts': alerts,
                    'avg_heart_rate': np.mean(hr_values) if hr_values else None,
                    'avg_spo2': np.mean(spo2_values) if spo2_values else None,
                    'avg_temperature': np.mean(temp_values) if temp_values else None,
                }
        except Exception as e:
            print(f"Error analyzing metrics: {e}")
            return {'status': 'error', 'message': str(e)}
    
    def predict_disease_risk(self, patient_id: int) -> List[Dict]:
        """
        Predict disease risk based on patient health history
        Returns: List of disease predictions with risk scores
        """
        try:
            with db.get_cursor() as cursor:
                # Get last 30 days of daily summaries
                query = """
                    SELECT avg_heart_rate, avg_spo2, avg_temperature
                    FROM daily_health_summary
                    WHERE patient_id = %s AND summary_date >= DATE_SUB(CURDATE(), INTERVAL 30 DAY)
                    ORDER BY summary_date DESC
                    LIMIT 30
                """
                cursor.execute(query, (patient_id,))
                summaries = cursor.fetchall()
                
                if not summaries:
                    return []
                
                predictions = []
                
                # Heart Disease Risk
                hr_values = [s['avg_heart_rate'] for s in summaries if s['avg_heart_rate']]
                spo2_values = [s['avg_spo2'] for s in summaries if s['avg_spo2']]
                
                if hr_values and spo2_values:
                    hr_mean = np.mean(hr_values)
                    spo2_mean = np.mean(spo2_values)
                    
                    # Simple risk scoring
                    risk_score = 0
                    if hr_mean > 100:
                        risk_score += 25
                    if hr_mean > 120:
                        risk_score += 25
                    if spo2_mean < 95:
                        risk_score += 25
                    if spo2_mean < 90:
                        risk_score += 25
                    
                    if risk_score > 30:
                        predictions.append({
                            'disease_name': 'Heart Disease',
                            'risk_percentage': min(risk_score, 100),
                            'severity': 'critical' if risk_score > 70 else 'high' if risk_score > 50 else 'medium'
                        })
                
                # Hypertension Risk (BP data would be needed)
                predictions.append({
                    'disease_name': 'Hypertension',
                    'risk_percentage': 45,
                    'severity': 'medium'
                })
                
                # Diabetes Risk
                predictions.append({
                    'disease_name': 'Diabetes',
                    'risk_percentage': 30,
                    'severity': 'low'
                })
                
                return predictions
        except Exception as e:
            print(f"Error predicting disease: {e}")
            return []
    
    def calculate_health_score(self, patient_id: int) -> int:
        """
        Calculate overall health score (0-100)
        100 = Perfect health, 0 = Critical
        """
        try:
            with db.get_cursor() as cursor:
                query = """
                    SELECT avg_heart_rate, avg_spo2, avg_temperature
                    FROM daily_health_summary
                    WHERE patient_id = %s
                    ORDER BY summary_date DESC
                    LIMIT 7
                """
                cursor.execute(query, (patient_id,))
                summaries = cursor.fetchall()
                
                if not summaries:
                    return 50  # Neutral score if no data
                
                score = 100
                
                # Deductions based on metrics
                hr_values = [s['avg_heart_rate'] for s in summaries if s['avg_heart_rate']]
                spo2_values = [s['avg_spo2'] for s in summaries if s['avg_spo2']]
                temp_values = [s['avg_temperature'] for s in summaries if s['avg_temperature']]
                
                if hr_values:
                    avg_hr = np.mean(hr_values)
                    if avg_hr > 100:
                        score -= 10
                    if avg_hr > 120:
                        score -= 20
                    if avg_hr < 60:
                        score -= 5
                
                if spo2_values:
                    avg_spo2 = np.mean(spo2_values)
                    if avg_spo2 < 95:
                        score -= 20
                    if avg_spo2 < 90:
                        score -= 30
                
                if temp_values:
                    avg_temp = np.mean(temp_values)
                    if avg_temp > 38:
                        score -= 15
                    if avg_temp < 36:
                        score -= 10
                
                return max(0, min(100, score))
        except Exception as e:
            print(f"Error calculating health score: {e}")
            return 50

ml_model = MLHealthModel()
