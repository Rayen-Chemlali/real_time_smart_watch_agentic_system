# progress_tracker_agent.py
import time
import json
from groq_client import GroqLLMClient, GroqTTSClient

class ProgressTrackerAgent:
    def __init__(self):
        self.llm_client = GroqLLMClient()
        self.tts_client = GroqTTSClient()
        
        # Progress update timing
        self.last_update = None
        self.update_interval = 240  # 4 minutes in seconds
        
        # Milestone definitions
        self.milestones = {
            "calories": [50, 100, 150, 200, 300, 500, 750, 1000],
            "steps": [1000, 2500, 5000, 7500, 10000, 15000, 20000],
            "distance": [1000, 2000, 5000, 10000, 15000]  # in meters
        }
        
        # Track achieved milestones to avoid duplicates
        self.achieved_milestones = set()
        
        # Session tracking
        self.session_start_time = None
        self.session_stats = {
            "initial_calories": 0,
            "initial_steps": 0,
            "initial_distance": 0
        }
    
    def analyze(self, data, persona="energetic"):
        """Analyze progress data and generate updates"""
        updates = []
        current_time = time.time()
        
        # Initialize session if needed
        if self.session_start_time is None:
            self._initialize_session(data, current_time)
        
        # Check if it's time for a progress update
        if self._should_give_progress_update(current_time):
            progress_update = self._generate_progress_update(data, persona)
            if progress_update:
                updates.append(progress_update)
            self.last_update = current_time
        
        # Check for milestone achievements
        milestone_updates = self._check_milestones(data, persona)
        updates.extend(milestone_updates)
        
        return updates
    
    def _initialize_session(self, data, current_time):
        """Initialize session tracking"""
        self.session_start_time = current_time
        self.session_stats = {
            "initial_calories": data.get("calories_burned", 0),
            "initial_steps": data.get("steps", 0),
            "initial_distance": data.get("distance_meters", 0)
        }
    
    def _should_give_progress_update(self, current_time):
        """Check if it's time for a progress update"""
        if self.last_update is None:
            return True
        return (current_time - self.last_update) >= self.update_interval
    
    def _generate_progress_update(self, data, persona):
        """Generate progress update using Groq LLM"""
        session_duration = (time.time() - self.session_start_time) / 60  # in minutes
        
        # Calculate session progress
        calories_burned = data.get("calories_burned", 0) - self.session_stats["initial_calories"]
        steps_taken = data.get("steps", 0) - self.session_stats["initial_steps"]
        distance_covered = data.get("distance_meters", 0) - self.session_stats["initial_distance"]
        
        prompt = f"""
        Generate a {persona} progress update for the user's workout session.
        Session duration: {session_duration:.1f} minutes
        Calories burned this session: {calories_burned}
        Steps taken this session: {steps_taken}
        Distance covered this session: {distance_covered}m
        Current heart rate: {data.get('heart_rate', 'unknown')} BPM
        Current activity: {data.get('activity_type', 'working out')}
        
        Create an encouraging progress update that mentions their achievements.
        """
        
        context = f"Session progress: {calories_burned} cal, {steps_taken} steps, {distance_covered}m in {session_duration:.1f}min"
        
        message_text = self.llm_client.generate_message(prompt, context)
        
        # Generate TTS audio
        audio_result = self.tts_client.generate_speech_with_emotion(
            text=message_text,
            persona=persona,
            emotion_level="medium"
        )
        
        return {
            "type": "progress_update",
            "category": "general",
            "message": message_text,
            "audio": audio_result,
            "data": {
                "session_duration_minutes": round(session_duration, 1),
                "calories_burned": calories_burned,
                "steps_taken": steps_taken,
                "distance_meters": distance_covered,
                "current_heart_rate": data.get("heart_rate", 0),
                "activity": data.get("activity_type", "unknown")
            }
        }
    
    def _check_milestones(self, data, persona):
        """Check for milestone achievements"""
        milestone_updates = []
        
        # Check calorie milestones
        current_calories = data.get("calories_burned", 0)
        for milestone in self.milestones["calories"]:
            milestone_key = f"calories_{milestone}"
            if current_calories >= milestone and milestone_key not in self.achieved_milestones:
                self.achieved_milestones.add(milestone_key)
                update = self._generate_milestone_update("calories", milestone, current_calories, persona)
                milestone_updates.append(update)
        
        # Check step milestones
        current_steps = data.get("steps", 0)
        for milestone in self.milestones["steps"]:
            milestone_key = f"steps_{milestone}"
            if current_steps >= milestone and milestone_key not in self.achieved_milestones:
                self.achieved_milestones.add(milestone_key)
                update = self._generate_milestone_update("steps", milestone, current_steps, persona)
                milestone_updates.append(update)
        
        # Check distance milestones
        current_distance = data.get("distance_meters", 0)
        for milestone in self.milestones["distance"]:
            milestone_key = f"distance_{milestone}"
            if current_distance >= milestone and milestone_key not in self.achieved_milestones:
                self.achieved_milestones.add(milestone_key)
                update = self._generate_milestone_update("distance", milestone, current_distance, persona)
                milestone_updates.append(update)
        
        return milestone_updates
    
    def _generate_milestone_update(self, category, milestone, current_value, persona):
        """Generate milestone achievement message using Groq LLM"""
        
        # Format milestone display
        if category == "distance":
            milestone_display = f"{milestone/1000:.1f}km"
            current_display = f"{current_value/1000:.2f}km"
        elif category == "calories":
            milestone_display = f"{milestone} calories"
            current_display = f"{current_value} calories"
        else:  # steps
            milestone_display = f"{milestone:,} steps"
            current_display = f"{current_value:,} steps"
        
        prompt = f"""
        The user just achieved a {category} milestone: {milestone_display}!
        Their current {category}: {current_display}
        Generate a {persona} celebration message for this achievement.
        Make it exciting and motivating to keep them going.
        """
        
        context = f"Milestone achieved: {milestone_display} in {category}, current: {current_display}"
        
        message_text = self.llm_client.generate_message(prompt, context)
        
        # Generate TTS audio with high emotion for celebrations
        audio_result = self.tts_client.generate_speech_with_emotion(
            text=message_text,
            persona=persona,
            emotion_level="high"
        )
        
        return {
            "type": "milestone",
            "category": category,
            "message": message_text,
            "audio": audio_result,
            "data": {
                "milestone_achieved": milestone,
                "current_value": current_value,
                "milestone_display": milestone_display,
                "current_display": current_display
            }
        }
    
    def get_session_summary(self, data, persona="energetic"):
        """Generate session summary"""
        if self.session_start_time is None:
            return None
        
        session_duration = (time.time() - self.session_start_time) / 60  # in minutes
        calories_burned = data.get("calories_burned", 0) - self.session_stats["initial_calories"]
        steps_taken = data.get("steps", 0) - self.session_stats["initial_steps"]
        distance_covered = data.get("distance_meters", 0) - self.session_stats["initial_distance"]
        
        prompt = f"""
        Generate a {persona} workout session summary.
        Total duration: {session_duration:.1f} minutes
        Calories burned: {calories_burned}
        Steps taken: {steps_taken}
        Distance covered: {distance_covered}m ({distance_covered/1000:.2f}km)
        Milestones achieved: {len(self.achieved_milestones)}
        
        Create an encouraging summary that celebrates their accomplishments.
        """
        
        context = f"Session complete: {session_duration:.1f}min, {calories_burned}cal, {steps_taken} steps"
        
        message_text = self.llm_client.generate_message(prompt, context)
        
        audio_result = self.tts_client.generate_speech_with_emotion(
            text=message_text,
            persona=persona,
            emotion_level="high"
        )
        
        return {
            "type": "session_summary",
            "category": "completion",
            "message": message_text,
            "audio": audio_result,
            "data": {
                "duration_minutes": round(session_duration, 1),
                "calories_burned": calories_burned,
                "steps_taken": steps_taken,
                "distance_meters": distance_covered,
                "milestones_achieved": len(self.achieved_milestones)
            }
        }
    
    def reset_session(self):
        """Reset session tracking for new workout"""
        self.session_start_time = None
        self.last_update = None
        self.achieved_milestones = set()
        self.session_stats = {
            "initial_calories": 0,
            "initial_steps": 0,
            "initial_distance": 0
        }

# Usage example
if __name__ == "__main__":
    # Test the progress tracker agent
    progress_tracker = ProgressTrackerAgent()
    
    # Simulate workout data over time
    test_data_sequence = [
        {"calories_burned": 25, "steps": 500, "distance_meters": 400, "heart_rate": 85, "activity_type": "walking"},
        {"calories_burned": 55, "steps": 1200, "distance_meters": 950, "heart_rate": 110, "activity_type": "jogging"},
        {"calories_burned": 105, "steps": 2800, "distance_meters": 2200, "heart_rate": 135, "activity_type": "running"},
        {"calories_burned": 155, "steps": 4200, "distance_meters": 3500, "heart_rate": 145, "activity_type": "running"},
    ]
    
    for i, data in enumerate(test_data_sequence):
        print(f"\n--- Data Point {i+1} ---")
        updates = progress_tracker.analyze(data, persona="energetic")
        
        for update in updates:
            print(f"Update Type: {update['type']}")
            print(f"Category: {update['category']}")
            print(f"Message: {update['message']}")
            print(f"Audio Generated: {update['audio']['success']}")
            if update['audio']['success']:
                print(f"Audio File: {update['audio']['file_path']}")
        
        # Simulate time passing
        time.sleep(1)
    
    # Generate session summary
    print("\n--- Session Summary ---")
    summary = progress_tracker.get_session_summary(test_data_sequence[-1], persona="energetic")
    if summary:
        print(f"Summary: {summary['message']}")
        print(f"Audio Generated: {summary['audio']['success']}")