# health_monitor_agent.py
import time
import json
from groq_client import GroqLLMClient, GroqTTSClient

class HealthMonitorAgent:
    def __init__(self):
        self.llm_client = GroqLLMClient()
        self.tts_client = GroqTTSClient()
        
        # Health thresholds
        self.danger_thresholds = {
            "heart_rate_max": 185,
            "heart_rate_min": 50,
            "blood_oxygen_min": 90,
            "temperature_max": 39.0,
            "stress_level_max": 9
        }
        
        # Alert cooldown system (in seconds)
        self.alert_cooldowns = {
            "heart_rate_high": 30,
            "heart_rate_low": 60,
            "oxygen_low": 45,
            "temperature_high": 120,
            "stress_high": 180
        }
        
        self.last_alerts = {}
    
    def analyze(self, data, persona="energetic"):
        """Analyze health data and generate alerts if necessary"""
        alerts = []
        current_time = time.time()
        
        # Heart rate monitoring
        if data.get("heart_rate", 0) > self.danger_thresholds["heart_rate_max"]:
            if not self._is_in_cooldown("heart_rate_high", current_time):
                alert = self._generate_heart_rate_high_alert(data, persona)
                alerts.append(alert)
                self._set_cooldown("heart_rate_high", current_time)
        
        elif data.get("heart_rate", 0) < self.danger_thresholds["heart_rate_min"]:
            if not self._is_in_cooldown("heart_rate_low", current_time):
                alert = self._generate_heart_rate_low_alert(data, persona)
                alerts.append(alert)
                self._set_cooldown("heart_rate_low", current_time)
        
        # Blood oxygen monitoring
        if data.get("blood_oxygen_percentage", 100) < self.danger_thresholds["blood_oxygen_min"]:
            if not self._is_in_cooldown("oxygen_low", current_time):
                alert = self._generate_oxygen_low_alert(data, persona)
                alerts.append(alert)
                self._set_cooldown("oxygen_low", current_time)
        
        # Temperature monitoring
        if data.get("skin_temperature_celsius", 36) > self.danger_thresholds["temperature_max"]:
            if not self._is_in_cooldown("temperature_high", current_time):
                alert = self._generate_temperature_high_alert(data, persona)
                alerts.append(alert)
                self._set_cooldown("temperature_high", current_time)
        
        # Stress level monitoring
        if data.get("stress_level", 0) >= self.danger_thresholds["stress_level_max"]:
            if not self._is_in_cooldown("stress_high", current_time):
                alert = self._generate_stress_high_alert(data, persona)
                alerts.append(alert)
                self._set_cooldown("stress_high", current_time)
        
        return alerts
    
    def _generate_heart_rate_high_alert(self, data, persona):
        """Generate high heart rate alert using Groq LLM"""
        heart_rate = data.get("heart_rate", 0)
        
        prompt = f"""
        URGENT: User's heart rate is {heart_rate} BPM, which is dangerously high (above {self.danger_thresholds['heart_rate_max']} BPM).
        Generate a {persona} safety alert message to warn them to slow down immediately.
        Current activity: {data.get('activity_type', 'unknown')}
        """
        
        context = f"Heart rate danger zone: {heart_rate} BPM, Activity: {data.get('activity_type', 'workout')}"
        
        message_text = self.llm_client.generate_message(prompt, context)
        
        # Generate TTS audio
        audio_result = self.tts_client.generate_speech_with_emotion(
            text=message_text,
            persona=persona,
            emotion_level="high"
        )
        
        return {
            "type": "danger",
            "category": "heart_rate",
            "severity": "high",
            "message": message_text,
            "audio": audio_result,
            "data": {
                "current_value": heart_rate,
                "threshold": self.danger_thresholds["heart_rate_max"],
                "activity": data.get("activity_type", "unknown")
            }
        }
    
    def _generate_heart_rate_low_alert(self, data, persona):
        """Generate low heart rate alert using Groq LLM"""
        heart_rate = data.get("heart_rate", 0)
        
        prompt = f"""
        User's heart rate is {heart_rate} BPM, which is unusually low (below {self.danger_thresholds['heart_rate_min']} BPM).
        Generate a {persona} wellness check message to see if they're okay.
        Current activity: {data.get('activity_type', 'unknown')}
        """
        
        context = f"Heart rate low: {heart_rate} BPM, Activity: {data.get('activity_type', 'resting')}"
        
        message_text = self.llm_client.generate_message(prompt, context)
        
        audio_result = self.tts_client.generate_speech_with_emotion(
            text=message_text,
            persona=persona,
            emotion_level="medium"
        )
        
        return {
            "type": "warning",
            "category": "heart_rate",
            "severity": "medium",
            "message": message_text,
            "audio": audio_result,
            "data": {
                "current_value": heart_rate,
                "threshold": self.danger_thresholds["heart_rate_min"],
                "activity": data.get("activity_type", "unknown")
            }
        }
    
    def _generate_oxygen_low_alert(self, data, persona):
        """Generate low blood oxygen alert using Groq LLM"""
        oxygen = data.get("blood_oxygen_percentage", 0)
        
        prompt = f"""
        URGENT: User's blood oxygen is {oxygen}%, which is dangerously low (below {self.danger_thresholds['blood_oxygen_min']}%).
        Generate a {persona} emergency message telling them to take a break and breathe deeply.
        Current activity: {data.get('activity_type', 'unknown')}
        """
        
        context = f"Blood oxygen critical: {oxygen}%, Activity: {data.get('activity_type', 'workout')}"
        
        message_text = self.llm_client.generate_message(prompt, context)
        
        audio_result = self.tts_client.generate_speech_with_emotion(
            text=message_text,
            persona=persona,
            emotion_level="high"
        )
        
        return {
            "type": "danger",
            "category": "blood_oxygen",
            "severity": "high",
            "message": message_text,
            "audio": audio_result,
            "data": {
                "current_value": oxygen,
                "threshold": self.danger_thresholds["blood_oxygen_min"],
                "activity": data.get("activity_type", "unknown")
            }
        }
    
    def _generate_temperature_high_alert(self, data, persona):
        """Generate high temperature alert using Groq LLM"""
        temp = data.get("skin_temperature_celsius", 0)
        
        prompt = f"""
        User's body temperature is {temp}°C, which is high (above {self.danger_thresholds['temperature_max']}°C).
        Generate a {persona} message warning about overheating and suggesting cooling down.
        Current activity: {data.get('activity_type', 'unknown')}
        """
        
        context = f"Temperature high: {temp}°C, Activity: {data.get('activity_type', 'workout')}"
        
        message_text = self.llm_client.generate_message(prompt, context)
        
        audio_result = self.tts_client.generate_speech_with_emotion(
            text=message_text,
            persona=persona,
            emotion_level="medium"
        )
        
        return {
            "type": "warning",
            "category": "temperature",
            "severity": "medium",
            "message": message_text,
            "audio": audio_result,
            "data": {
                "current_value": temp,
                "threshold": self.danger_thresholds["temperature_max"],
                "activity": data.get("activity_type", "unknown")
            }
        }
    
    def _generate_stress_high_alert(self, data, persona):
        """Generate high stress alert using Groq LLM"""
        stress = data.get("stress_level", 0)
        
        prompt = f"""
        User's stress level is {stress}/10, which is very high (at maximum threshold).
        Generate a {persona} message suggesting stress management and relaxation techniques.
        Current activity: {data.get('activity_type', 'unknown')}
        """
        
        context = f"Stress level critical: {stress}/10, Activity: {data.get('activity_type', 'workout')}"
        
        message_text = self.llm_client.generate_message(prompt, context)
        
        audio_result = self.tts_client.generate_speech_with_emotion(
            text=message_text,
            persona=persona,
            emotion_level="medium"
        )
        
        return {
            "type": "warning",
            "category": "stress",
            "severity": "medium",
            "message": message_text,
            "audio": audio_result,
            "data": {
                "current_value": stress,
                "threshold": self.danger_thresholds["stress_level_max"],
                "activity": data.get("activity_type", "unknown")
            }
        }
    
    def _is_in_cooldown(self, alert_type, current_time):
        """Check if alert type is in cooldown period"""
        if alert_type not in self.last_alerts:
            return False
        
        last_alert_time = self.last_alerts[alert_type]
        cooldown_period = self.alert_cooldowns[alert_type]
        
        return (current_time - last_alert_time) < cooldown_period
    
    def _set_cooldown(self, alert_type, current_time):
        """Set cooldown for alert type"""
        self.last_alerts[alert_type] = current_time

# Usage example
if __name__ == "__main__":
    # Test the health monitor agent
    health_monitor = HealthMonitorAgent()
    
    # Test with dangerous heart rate
    test_data = {
        "heart_rate": 190,
        "blood_oxygen_percentage": 88,
        "skin_temperature_celsius": 39.5,
        "stress_level": 9,
        "activity_type": "sprinting"
    }
    
    alerts = health_monitor.analyze(test_data, persona="strict")
    
    for alert in alerts:
        print(f"Alert Type: {alert['type']}")
        print(f"Category: {alert['category']}")
        print(f"Message: {alert['message']}")
        print(f"Audio Generated: {alert['audio']['success']}")
        if alert['audio']['success']:
            print(f"Audio File: {alert['audio']['file_path']}")
        print("---")