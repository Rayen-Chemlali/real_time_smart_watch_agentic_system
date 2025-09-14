# main_orchestrator.py
import time
import json
import threading
import queue
import os
from pathlib import Path

# Import all agents
from health_monitor_agent import HealthMonitorAgent
from progress_tracker_agent import ProgressTrackerAgent
from context_analyzer_agent import ContextAnalyzerAgent
from groq_client import GroqLLMClient, GroqTTSClient

class FitnessAssistantOrchestrator:
    def __init__(self, selected_persona="energetic"):
        # Initialize all agents
        self.health_monitor = HealthMonitorAgent()
        self.progress_tracker = ProgressTrackerAgent()
        self.context_analyzer = ContextAnalyzerAgent()
        
        # Initialize Groq clients
        self.llm_client = GroqLLMClient()
        self.tts_client = GroqTTSClient()
        
        # Persona settings
        self.selected_persona = selected_persona
        self.available_personas = ["strict", "calm", "energetic"]
        
        # Message processing
        self.message_queue = queue.Queue()
        self.is_processing = False
        self.processing_thread = None
        
        # Data storage
        self.historical_data = []
        self.current_session_data = []
        
        # Configuration
        self.config = {
            "max_historical_data": 100,
            "audio_output_dir": "audio_outputs",
            "enable_audio": True,
            "priority_alerts": ["danger", "milestone"],
            "message_cooldown": 2.0  # seconds between messages
        }
        
        # Create audio output directory
        self._setup_audio_directory()
        
        # Statistics
        self.stats = {
            "messages_generated": 0,
            "alerts_sent": 0,
            "milestones_achieved": 0,
            "session_start": None
        }
    
    def _setup_audio_directory(self):
        """Create directory for audio outputs"""
        audio_dir = Path(self.config["audio_output_dir"])
        audio_dir.mkdir(exist_ok=True)
    
    def start_processing(self):
        """Start the message processing thread"""
        if not self.is_processing:
            self.is_processing = True
            self.processing_thread = threading.Thread(target=self._process_message_queue)
            self.processing_thread.daemon = True
            self.processing_thread.start()
            print("🚀 Fitness Assistant started processing")
    
    def stop_processing(self):
        """Stop the message processing thread"""
        self.is_processing = False
        if self.processing_thread:
            self.processing_thread.join(timeout=5)
        print("⏹️ Fitness Assistant stopped processing")
    
    def process_smartwatch_data(self, smartwatch_data):
        """Main method to process incoming smartwatch data"""
        try:
            print(f"📊 Processing data: HR={smartwatch_data.get('heart_rate')}bpm, "
                  f"Activity={smartwatch_data.get('activity_type', 'unknown')}")
            
            # Store data
            self.current_session_data.append(smartwatch_data)
            self._update_historical_data(smartwatch_data)
            
            # Initialize session stats if needed
            if self.stats["session_start"] is None:
                self.stats["session_start"] = time.time()
            
            # Process through all agents in parallel
            all_messages = []
            
            # Health monitoring (highest priority)
            health_alerts = self.health_monitor.analyze(smartwatch_data, self.selected_persona)
            all_messages.extend(health_alerts)
            
            # Progress tracking
            progress_updates = self.progress_tracker.analyze(smartwatch_data, self.selected_persona)
            all_messages.extend(progress_updates)
            
            # Context analysis
            context_insights = self.context_analyzer.analyze(
                smartwatch_data, 
                self.historical_data, 
                self.selected_persona
            )
            all_messages.extend(context_insights)
            
            # Queue messages for processing
            for message in all_messages:
                self._queue_message(message)
            
            # Update statistics
            self.stats["messages_generated"] += len(all_messages)
            self.stats["alerts_sent"] += len([m for m in all_messages if m["type"] in ["danger", "warning"]])
            self.stats["milestones_achieved"] += len([m for m in all_messages if m["type"] == "milestone"])
            
        except Exception as e:
            print(f"❌ Error processing smartwatch data: {e}")
    
    def _update_historical_data(self, data):
        """Update historical data with size limit"""
        self.historical_data.append(data)
        if len(self.historical_data) > self.config["max_historical_data"]:
            self.historical_data = self.historical_data[-self.config["max_historical_data"]:]
    
    def _queue_message(self, message):
        """Queue message for processing with priority"""
        priority = self._get_message_priority(message)
        self.message_queue.put({
            "priority": priority,
            "timestamp": time.time(),
            "message": message
        })
    
    def _get_message_priority(self, message):
        """Determine message priority (lower number = higher priority)"""
        priority_map = {
            "danger": 1,
            "warning": 2,
            "milestone": 3,
            "progress_update": 4,
            "contextual": 5,
            "motivational": 6
        }
        return priority_map.get(message["type"], 10)
    
    def _process_message_queue(self):
        """Process messages from the queue"""
        last_message_time = 0
        
        while self.is_processing:
            try:
                # Get message with timeout
                try:
                    queued_item = self.message_queue.get(timeout=1)
                except queue.Empty:
                    continue
                
                # Check cooldown
                current_time = time.time()
                if current_time - last_message_time < self.config["message_cooldown"]:
                    time.sleep(self.config["message_cooldown"] - (current_time - last_message_time))
                
                # Process the message
                self._handle_message(queued_item["message"])
                last_message_time = time.time()
                
            except Exception as e:
                print(f"❌ Error processing message queue: {e}")
    
    def _handle_message(self, message):
        """Handle individual message"""
        try:
            print(f"🎵 Processing {message['type']} message: {message['message'][:50]}...")
            
            # Play audio if enabled and available
            if self.config["enable_audio"] and message.get("audio"):
                audio_result = message["audio"]
                if audio_result.get("success"):
                    self._play_audio_message(audio_result)
                else:
                    print(f"⚠️ Audio generation failed: {audio_result.get('error', 'Unknown error')}")
            
            # Log message
            self._log_message(message)
            
        except Exception as e:
            print(f"❌ Error handling message: {e}")
    
    def _play_audio_message(self, audio_result):
        """Play audio message"""
        try:
            if "file_path" in audio_result:
                print(f"🔊 Audio ready: {audio_result['file_path']}")
                # Here you would integrate with your audio playback system
                # For example, using pygame, playsound, or system commands
                
                # Example using system command (works on most systems):
                # os.system(f"play {audio_result['file_path']}")  # Linux/Mac with sox
                # os.system(f"start {audio_result['file_path']}")  # Windows
                
        except Exception as e:
            print(f"❌ Error playing audio: {e}")
    
    def _log_message(self, message):
        """Log message for debugging and analysis"""
        log_entry = {
            "timestamp": time.time(),
            "type": message["type"],
            "category": message["category"],
            "message": message["message"],
            "persona": self.selected_persona,
            "data": message.get("data", {})
        }
        
        # You could save to file, database, etc.
        print(f"📝 [{message['type'].upper()}] {message['message']}")
    
    def change_persona(self, new_persona):
        """Change the AI persona"""
        if new_persona in self.available_personas:
            old_persona = self.selected_persona
            self.selected_persona = new_persona
            print(f"✅ Persona changed from {old_persona} to {new_persona}")
            
            # Generate persona change announcement
            self._announce_persona_change(old_persona, new_persona)
            return True
        else:
            print(f"❌ Invalid persona: {new_persona}. Available: {self.available_personas}")
            return False
    
    def _announce_persona_change(self, old_persona, new_persona):
        """Announce persona change to user"""
        try:
            prompt = f"""
            Generate a brief message announcing a persona change from {old_persona} to {new_persona}.
            Make it in the style of the new {new_persona} persona.
            Keep it short and welcoming.
            """
            
            message_text = self.llm_client.generate_message(
                prompt, 
                context=f"Persona transition: {old_persona} → {new_persona}"
            )
            
            audio_result = self.tts_client.generate_speech_with_emotion(
                text=message_text,
                persona=new_persona,
                emotion_level="medium"
            )
            
            announcement = {
                "type": "system",
                "category": "persona_change",
                "message": message_text,
                "audio": audio_result,
                "data": {"old_persona": old_persona, "new_persona": new_persona}
            }
            
            self._queue_message(announcement)
            
        except Exception as e:
            print(f"❌ Error generating persona change announcement: {e}")
    
    def get_session_stats(self):
        """Get current session statistics"""
        session_duration = 0
        if self.stats["session_start"]:
            session_duration = time.time() - self.stats["session_start"]
        
        current_data = self.current_session_data[-1] if self.current_session_data else {}
        
        return {
            "session_duration_minutes": round(session_duration / 60, 1),
            "messages_generated": self.stats["messages_generated"],
            "alerts_sent": self.stats["alerts_sent"],
            "milestones_achieved": self.stats["milestones_achieved"],
            "current_persona": self.selected_persona,
            "data_points_processed": len(self.current_session_data),
            "queue_size": self.message_queue.qsize(),
            "current_heart_rate": current_data.get("heart_rate", 0),
            "current_activity": current_data.get("activity_type", "unknown"),
            "current_calories": current_data.get("calories_burned", 0)
        }
    
    def generate_session_summary(self):
        """Generate comprehensive session summary"""
        if not self.current_session_data:
            return None
        
        stats = self.get_session_stats()
        final_data = self.current_session_data[-1]
        
        # Get summaries from all agents
        progress_summary = self.progress_tracker.get_session_summary(final_data, self.selected_persona)
        context_analysis = self.context_analyzer.get_workout_analysis(self.selected_persona)
        
        # Generate overall summary
        prompt = f"""
        Generate a {self.selected_persona} comprehensive fitness session summary.
        
        Session duration: {stats['session_duration_minutes']} minutes
        Messages generated: {stats['messages_generated']}
        Alerts sent: {stats['alerts_sent']}
        Milestones achieved: {stats['milestones_achieved']}
        Final heart rate: {final_data.get('heart_rate', 0)} BPM
        Final calories: {final_data.get('calories_burned', 0)}
        Final activity: {final_data.get('activity_type', 'completed')}
        
        Create an encouraging and comprehensive session wrap-up.
        """
        
        context = f"Session summary: {stats['session_duration_minutes']}min, {stats['milestones_achieved']} milestones"
        
        message_text = self.llm_client.generate_message(prompt, context)
        
        audio_result = self.tts_client.generate_speech_with_emotion(
            text=message_text,
            persona=self.selected_persona,
            emotion_level="high"
        )
        
        return {
            "type": "session_summary",
            "category": "completion",
            "message": message_text,
            "audio": audio_result,
        return {
            "type": "session_summary",
            "category": "completion",
            "message": message_text,
            "audio": audio_result,
            "stats": stats,
            "progress_summary": progress_summary,
            "context_analysis": context_analysis
        }
    
    def reset_session(self):
        """Reset session data for new workout"""
        self.current_session_data = []
        self.progress_tracker.reset_session()
        self.stats = {
            "messages_generated": 0,
            "alerts_sent": 0,
            "milestones_achieved": 0,
            "session_start": None
        }
        print("🔄 Session reset complete")
    
    def emergency_stop(self):
        """Emergency stop all processing"""
        self.stop_processing()
        
        # Generate emergency message
        emergency_message = self.llm_client.generate_message(
            f"Generate a {self.selected_persona} emergency stop message for workout safety.",
            context="Emergency stop activated, workout halted for safety"
        )
        
        audio_result = self.tts_client.generate_speech_with_emotion(
            text=emergency_message,
            persona=self.selected_persona,
            emotion_level="high"
        )
        
        # Play immediately
        if audio_result.get("success"):
            self._play_audio_message(audio_result)
        
        print("🚨 EMERGENCY STOP ACTIVATED")
        return emergency_message

# Demo class for testing
class FitnessAssistantDemo:
    def __init__(self, persona="energetic"):
        self.orchestrator = FitnessAssistantOrchestrator(persona)
        self.is_running = False
        self.demo_data = [
            {
                "timestamp": "2025-09-14T10:00:00Z",
                "user_id": "demo_user",
                "device_id": "smartwatch_demo",
                "heart_rate": 72,
                "calories_burned": 45,
                "steps": 1250,
                "distance_meters": 980,
                "speed_kmh": 0,
                "blood_oxygen_percentage": 98,
                "skin_temperature_celsius": 36.2,
                "stress_level": 2,
                "activity_type": "resting",
                "workout_session_id": "demo_session_001"
            },
            {
                "timestamp": "2025-09-14T10:05:00Z",
                "user_id": "demo_user",
                "device_id": "smartwatch_demo",
                "heart_rate": 135,
                "calories_burned": 75,
                "steps": 1680,
                "distance_meters": 1320,
                "speed_kmh": 8.5,
                "blood_oxygen_percentage": 95,
                "skin_temperature_celsius": 37.1,
                "stress_level": 6,
                "activity_type": "running",
                "workout_session_id": "demo_session_001"
            },
            {
                "timestamp": "2025-09-14T10:10:00Z",
                "user_id": "demo_user",
                "device_id": "smartwatch_demo",
                "heart_rate": 165,
                "calories_burned": 110,
                "steps": 2200,
                "distance_meters": 1850,
                "speed_kmh": 12.1,
                "blood_oxygen_percentage": 93,
                "skin_temperature_celsius": 37.8,
                "stress_level": 8,
                "activity_type": "intense_running",
                "workout_session_id": "demo_session_001"
            },
            {
                "timestamp": "2025-09-14T10:15:00Z",
                "user_id": "demo_user",
                "device_id": "smartwatch_demo",
                "heart_rate": 190,  # Danger zone!
                "calories_burned": 155,
                "steps": 2800,
                "distance_meters": 2400,
                "speed_kmh": 15.2,
                "blood_oxygen_percentage": 89,  # Low oxygen!
                "skin_temperature_celsius": 38.5,
                "stress_level": 9,
                "activity_type": "sprinting",
                "workout_session_id": "demo_session_001"
            },
            {
                "timestamp": "2025-09-14T10:20:00Z",
                "user_id": "demo_user",
                "device_id": "smartwatch_demo",
                "heart_rate": 145,
                "calories_burned": 180,
                "steps": 3100,
                "distance_meters": 2800,
                "speed_kmh": 6.8,
                "blood_oxygen_percentage": 96,
                "skin_temperature_celsius": 37.2,
                "stress_level": 5,
                "activity_type": "recovery_jog",
                "workout_session_id": "demo_session_001"
            }
        ]
    
    def start_demo(self, interval=5):
        """Start demo with simulated data"""
        print(f"🚀 Starting Fitness Assistant Demo with {self.orchestrator.selected_persona} persona")
        
        self.orchestrator.start_processing()
        self.is_running = True
        
        data_index = 0
        while self.is_running and data_index < len(self.demo_data):
            current_data = self.demo_data[data_index].copy()
            current_data["timestamp"] = time.strftime("%Y-%m-%dT%H:%M:%SZ")
            
            print(f"\n--- Demo Step {data_index + 1}/{len(self.demo_data)} ---")
            self.orchestrator.process_smartwatch_data(current_data)
            
            # Show current stats
            stats = self.orchestrator.get_session_stats()
            print(f"📊 Session Stats: {stats['session_duration_minutes']}min, "
                  f"{stats['messages_generated']} messages, {stats['alerts_sent']} alerts")
            
            data_index += 1
            
            if self.is_running:
                time.sleep(interval)
        
        # Generate session summary
        if self.is_running:
            print("\n=== GENERATING SESSION SUMMARY ===")
            summary = self.orchestrator.generate_session_summary()
            if summary:
                print(f"📋 Summary: {summary['message']}")
    
    def stop_demo(self):
        """Stop the demo"""
        self.is_running = False
        self.orchestrator.stop_processing()
        print("⏹️ Demo stopped")
    
    def change_persona_demo(self, new_persona):
        """Change persona during demo"""
        success = self.orchestrator.change_persona(new_persona)
        if success:
            print(f"✨ Demo now using {new_persona} persona")
        return success
    
    def trigger_emergency_demo(self):
        """Trigger emergency stop demo"""
        print("🚨 Triggering emergency stop...")
        message = self.orchestrator.emergency_stop()
        print(f"Emergency message: {message}")

# Usage and testing
if __name__ == "__main__":
    # Create demo instance
    demo = FitnessAssistantDemo(persona="energetic")
    
    try:
        print("=== FITNESS ASSISTANT DEMO ===")
        print("Available commands during demo:")
        print("- Press Ctrl+C to stop demo")
        print("- Demo will run through 5 data points automatically")
        print("- Watch for different types of messages and alerts")
        
        # Start the demo
        demo.start_demo(interval=3)  # 3 seconds between data points
        
        # Demo persona changes
        print("\n=== TESTING PERSONA CHANGES ===")
        demo.change_persona_demo("strict")
        time.sleep(2)
        demo.change_persona_demo("calm")
        time.sleep(2)
        demo.change_persona_demo("energetic")
        
        # Keep demo running for a bit more
        time.sleep(5)
        
    except KeyboardInterrupt:
        print("\n🛑 Demo interrupted by user")
    
    finally:
        demo.stop_demo()
        print("✅ Demo completed successfully")
        
        # Show final stats
        final_stats = demo.orchestrator.get_session_stats()
        print(f"\n📊 Final Statistics:")
        print(f"   Duration: {final_stats['session_duration_minutes']} minutes")
        print(f"   Messages: {final_stats['messages_generated']}")
        print(f"   Alerts: {final_stats['alerts_sent']}")
        print(f"   Milestones: {final_stats['milestones_achieved']}")
        print(f"   Final Persona: {final_stats['current_persona']}")