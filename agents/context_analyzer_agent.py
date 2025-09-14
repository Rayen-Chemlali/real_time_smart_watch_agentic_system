# context_analyzer_agent.py
import time
import json
import statistics
from datetime import datetime, timedelta
from groq_client import GroqLLMClient, GroqTTSClient

class ContextAnalyzerAgent:
    def __init__(self):
        self.llm_client = GroqLLMClient()
        self.tts_client = GroqTTSClient()
        
        # Store current workout data
        self.current_workout = {
            "id": None,
            "start_time": None,
            "activities": [],
            "transitions": []
        }
        
        # Store historical workout data
        self.workout_history = []
        
        # Pattern tracking
        self.patterns = {
            "performance_trends": [],
            "activity_preferences": {},
            "time_patterns": {},
            "improvement_metrics": []
        }
        
        # Context insight timing
        self.last_insight = None
        self.insight_interval = 300  # 5 minutes
    
    def analyze(self, data, historical_data=None, persona="energetic"):
        """Analyze workout context and generate insights"""
        insights = []
        current_time = time.time()
        
        # Update current workout tracking
        self._update_workout_tracking(data, current_time)
        
        # Generate contextual insights if it's time
        if self._should_generate_insight(current_time):
            contextual_insights = self._generate_contextual_insights(data, historical_data, persona)
            insights.extend(contextual_insights)
            self.last_insight = current_time
        
        # Check for activity transitions
        transition_insights = self._analyze_activity_transitions(data, persona)
        insights.extend(transition_insights)
        
        # Analyze performance patterns
        pattern_insights = self._analyze_performance_patterns(data, historical_data, persona)
        insights.extend(pattern_insights)
        
        return insights
    
    def _update_workout_tracking(self, data, current_time):
        """Update current workout session tracking"""
        workout_id = data.get("workout_session_id")
        
        if workout_id and workout_id != self.current_workout["id"]:
            # New workout session started
            if self.current_workout["id"] is not None:
                # Save previous workout to history
                self.workout_history.append(self.current_workout.copy())
            
            # Initialize new workout
            self.current_workout = {
                "id": workout_id,
                "start_time": current_time,
                "activities": [],
                "transitions": []
            }
        
        # Add current data point
        if workout_id:
            self.current_workout["activities"].append({
                "timestamp": current_time,
                "data": data.copy()
            })
    
    def _should_generate_insight(self, current_time):
        """Check if it's time to generate contextual insights"""
        if self.last_insight is None:
            return True
        return (current_time - self.last_insight) >= self.insight_interval
    
    def _generate_contextual_insights(self, data, historical_data, persona):
        """Generate contextual insights using historical comparison"""
        insights = []
        
        # Compare with historical performance
        if historical_data and len(historical_data) > 0:
            historical_insight = self._compare_with_history(data, historical_data, persona)
            if historical_insight:
                insights.append(historical_insight)
        
        # Analyze workout progression
        progression_insight = self._analyze_workout_progression(data, persona)
        if progression_insight:
            insights.append(progression_insight)
        
        # Generate motivational context
        motivational_insight = self._generate_motivational_context(data, persona)
        if motivational_insight:
            insights.append(motivational_insight)
        
        return insights
    
    def _compare_with_history(self, data, historical_data, persona):
        """Compare current performance with historical data"""
        if len(historical_data) < 3:  # Need at least 3 data points for comparison
            return None
        
        # Calculate historical averages
        historical_hr = [d.get("heart_rate", 0) for d in historical_data if d.get("heart_rate", 0) > 0]
        historical_calories = [d.get("calories_burned", 0) for d in historical_data]
        
        if not historical_hr:
            return None
        
        avg_hr = statistics.mean(historical_hr)
        avg_calories_rate = statistics.mean(historical_calories) / len(historical_data)  # rough rate
        
        current_hr = data.get("heart_rate", 0)
        current_calories = data.get("calories_burned", 0)
        
        # Determine comparison type
        hr_diff = current_hr - avg_hr
        performance_trend = "similar"
        
        if abs(hr_diff) > 15:
            performance_trend = "higher" if hr_diff > 0 else "lower"
        
        prompt = f"""
        Generate a {persona} contextual insight comparing current performance with historical data.
        
        Current heart rate: {current_hr} BPM
        Historical average heart rate: {avg_hr:.1f} BPM
        Heart rate difference: {hr_diff:.1f} BPM ({performance_trend})
        
        Current activity: {data.get('activity_type', 'workout')}
        Current calories: {current_calories}
        
        Create an encouraging message that acknowledges their performance trend and provides context.
        """
        
        context = f"Performance comparison: {current_hr} vs {avg_hr:.1f} avg HR, trend: {performance_trend}"
        
        message_text = self.llm_client.generate_message(prompt, context)
        
        audio_result = self.tts_client.generate_speech_with_emotion(
            text=message_text,
            persona=persona,
            emotion_level="medium"
        )
        
        return {
            "type": "contextual",
            "category": "historical_comparison",
            "message": message_text,
            "audio": audio_result,
            "data": {
                "current_hr": current_hr,
                "average_hr": round(avg_hr, 1),
                "hr_difference": round(hr_diff, 1),
                "trend": performance_trend
            }
        }
    
    def _analyze_workout_progression(self, data, persona):
        """Analyze progression within current workout"""
        if len(self.current_workout["activities"]) < 3:
            return None
        
        # Get recent activities
        recent_activities = self.current_workout["activities"][-3:]
        workout_duration = (time.time() - self.current_workout["start_time"]) / 60  # minutes
        
        # Calculate progression trends
        heart_rates = [a["data"].get("heart_rate", 0) for a in recent_activities]
        calories = [a["data"].get("calories_burned", 0) for a in recent_activities]
        
        hr_trend = "stable"
        if len(set(heart_rates)) > 1:  # HR is changing
            if heart_rates[-1] > heart_rates[0]:
                hr_trend = "increasing"
            else:
                hr_trend = "decreasing"
        
        prompt = f"""
        Generate a {persona} workout progression insight.
        
        Workout duration: {workout_duration:.1f} minutes
        Recent heart rate trend: {hr_trend}
        Current heart rate: {heart_rates[-1]} BPM
        Current activity: {data.get('activity_type', 'workout')}
        Calories burned: {calories[-1]}
        
        Create a motivating message about their workout progression and endurance.
        """
        
        context = f"Workout progression: {workout_duration:.1f}min, HR trend: {hr_trend}"
        
        message_text = self.llm_client.generate_message(prompt, context)
        
        audio_result = self.tts_client.generate_speech_with_emotion(
            text=message_text,
            persona=persona,
            emotion_level="medium"
        )
        
        return {
            "type": "contextual",
            "category": "workout_progression",
            "message": message_text,
            "audio": audio_result,
            "data": {
                "workout_duration_minutes": round(workout_duration, 1),
                "heart_rate_trend": hr_trend,
                "current_heart_rate": heart_rates[-1],
                "activity": data.get("activity_type", "unknown")
            }
        }
    
    def _generate_motivational_context(self, data, persona):
        """Generate motivational insights based on current context"""
        current_time = datetime.now()
        hour = current_time.hour
        
        # Determine time context
        time_context = "morning"
        if 12 <= hour < 17:
            time_context = "afternoon"
        elif 17 <= hour < 21:
            time_context = "evening"
        elif hour >= 21 or hour < 6:
            time_context = "late"
        
        # Activity context
        activity = data.get("activity_type", "workout")
        heart_rate = data.get("heart_rate", 0)
        
        # Determine intensity level
        intensity = "low"
        if heart_rate > 140:
            intensity = "high"
        elif heart_rate > 100:
            intensity = "moderate"
        
        prompt = f"""
        Generate a {persona} motivational message with contextual awareness.
        
        Time of day: {time_context}
        Current activity: {activity}
        Workout intensity: {intensity}
        Heart rate: {heart_rate} BPM
        
        Create an encouraging message that acknowledges the time context and their effort level.
        """
        
        context = f"Motivational context: {time_context} {activity} at {intensity} intensity"
        
        message_text = self.llm_client.generate_message(prompt, context)
        
        audio_result = self.tts_client.generate_speech_with_emotion(
            text=message_text,
            persona=persona,
            emotion_level="medium"
        )
        
        return {
            "type": "motivational",
            "category": "contextual_encouragement",
            "message": message_text,
            "audio": audio_result,
            "data": {
                "time_context": time_context,
                "activity": activity,
                "intensity": intensity,
                "heart_rate": heart_rate
            }
        }
    
    def _analyze_activity_transitions(self, data, persona):
        """Analyze transitions between activities"""
        insights = []
        
        if len(self.current_workout["activities"]) < 2:
            return insights
        
        current_activity = data.get("activity_type", "unknown")
        previous_activity = self.current_workout["activities"][-1]["data"].get("activity_type", "unknown")
        
        if current_activity != previous_activity:
            # Activity transition detected
            transition_insight = self._generate_transition_insight(
                previous_activity, current_activity, data, persona
            )
            insights.append(transition_insight)
            
            # Record transition
            self.current_workout["transitions"].append({
                "timestamp": time.time(),
                "from": previous_activity,
                "to": current_activity
            })
        
        return insights
    
    def _generate_transition_insight(self, from_activity, to_activity, data, persona):
        """Generate insight for activity transitions"""
        heart_rate = data.get("heart_rate", 0)
        
        prompt = f"""
        Generate a {persona} message acknowledging an activity transition.
        
        Transitioned from: {from_activity}
        Transitioned to: {to_activity}
        Current heart rate: {heart_rate} BPM
        
        Create an encouraging message about the activity change and adaptation.
        """
        
        context = f"Activity transition: {from_activity} → {to_activity}, HR: {heart_rate}"
        
        message_text = self.llm_client.generate_message(prompt, context)
        
        audio_result = self.tts_client.generate_speech_with_emotion(
            text=message_text,
            persona=persona,
            emotion_level="medium"
        )
        
        return {
            "type": "contextual",
            "category": "activity_transition",
            "message": message_text,
            "audio": audio_result,
            "data": {
                "from_activity": from_activity,
                "to_activity": to_activity,
                "heart_rate": heart_rate
            }
        }
    
    def _analyze_performance_patterns(self, data, historical_data, persona):
        """Analyze long-term performance patterns"""
        insights = []
        
        if not historical_data or len(historical_data) < 5:
            return insights
        
        # Analyze consistency patterns
        consistency_insight = self._analyze_consistency_patterns(data, historical_data, persona)
        if consistency_insight:
            insights.append(consistency_insight)
        
        return insights
    
    def _analyze_consistency_patterns(self, data, historical_data, persona):
        """Analyze workout consistency patterns"""
        # Simple consistency check based on activity levels
        recent_activities = [d.get("activity_type", "unknown") for d in historical_data[-5:]]
        current_activity = data.get("activity_type", "unknown")
        
        # Check for consistent activity type
        if recent_activities.count(current_activity) >= 3:
            consistency_type = "activity_consistency"
        else:
            consistency_type = "activity_variety"
        
        prompt = f"""
        Generate a {persona} message about workout consistency patterns.
        
        Current activity: {current_activity}
        Recent activity pattern: {consistency_type}
        Pattern detected in recent workouts: {', '.join(recent_activities[-3:])}
        
        Create an encouraging message about their workout patterns and consistency.
        """
        
        context = f"Pattern analysis: {consistency_type} in {current_activity}"
        
        message_text = self.llm_client.generate_message(prompt, context)
        
        audio_result = self.tts_client.generate_speech_with_emotion(
            text=message_text,
            persona=persona,
            emotion_level="medium"
        )
        
        return {
            "type": "pattern",
            "category": "consistency_analysis",
            "message": message_text,
            "audio": audio_result,
            "data": {
                "current_activity": current_activity,
                "consistency_type": consistency_type,
                "recent_pattern": recent_activities[-3:]
            }
        }
    
    def get_workout_analysis(self, persona="energetic"):
        """Generate comprehensive workout analysis"""
        if not self.current_workout["activities"]:
            return None
        
        workout_duration = (time.time() - self.current_workout["start_time"]) / 60
        total_transitions = len(self.current_workout["transitions"])
        activities_performed = list(set([a["data"].get("activity_type", "unknown") 
                                       for a in self.current_workout["activities"]]))
        
        prompt = f"""
        Generate a {persona} comprehensive workout analysis summary.
        
        Workout duration: {workout_duration:.1f} minutes
        Activities performed: {', '.join(activities_performed)}
        Activity transitions: {total_transitions}
        Total data points tracked: {len(self.current_workout["activities"])}
        
        Create an insightful summary of their workout patterns and performance.
        """
        
        context = f"Workout analysis: {workout_duration:.1f}min, {len(activities_performed)} activities"
        
        message_text = self.llm_client.generate_message(prompt, context)
        
        audio_result = self.tts_client.generate_speech_with_emotion(
            text=message_text,
            persona=persona,
            emotion_level="medium"
        )
        
        return {
            "type": "analysis",
            "category": "workout_summary",
            "message": message_text,
            "audio": audio_result,
            "data": {
                "workout_duration_minutes": round(workout_duration, 1),
                "activities_performed": activities_performed,
                "total_transitions": total_transitions,
                "data_points_tracked": len(self.current_workout["activities"])
            }
        }

# Usage example
if __name__ == "__main__":
    # Test the context analyzer agent
    context_analyzer = ContextAnalyzerAgent()
    
    # Simulate historical data
    historical_data = [
        {"heart_rate": 120, "activity_type": "jogging", "calories_burned": 80},
        {"heart_rate": 115, "activity_type": "jogging", "calories_burned": 85},
        {"heart_rate": 125, "activity_type": "running", "calories_burned": 110},
        {"heart_rate": 118, "activity_type": "jogging", "calories_burned": 95},
        {"heart_rate": 130, "activity_type": "running", "calories_burned": 120},
    ]
    
    # Test with current workout data
    test_data_sequence = [
        {"heart_rate": 85, "activity_type": "walking", "calories_burned": 45, "workout_session_id": "workout_001"},
        {"heart_rate": 110, "activity_type": "jogging", "calories_burned": 75, "workout_session_id": "workout_001"},
        {"heart_rate": 135, "activity_type": "running", "calories_burned": 115, "workout_session_id": "workout_001"},
        {"heart_rate": 145, "activity_type": "running", "calories_burned": 155, "workout_session_id": "workout_001"},
    ]
    
    for i, data in enumerate(test_data_sequence):
        print(f"\n--- Analysis Point {i+1} ---")
        insights = context_analyzer.analyze(data, historical_data, persona="calm")
        
        for insight in insights:
            print(f"Insight Type: {insight['type']}")
            print(f"Category: {insight['category']}")
            print(f"Message: {insight['message']}")
            print(f"Audio Generated: {insight['audio']['success']}")
            if insight['audio']['success']:
                print(f"Audio File: {insight['audio']['file_path']}")
        
        # Simulate time passing
        time.sleep(2)
    
    # Generate workout analysis
    print("\n--- Workout Analysis ---")
    analysis = context_analyzer.get_workout_analysis(persona="energetic")
    if analysis:
        print(f"Analysis: {analysis['message']}")
        print(f"Audio Generated: {analysis['audio']['success']}")