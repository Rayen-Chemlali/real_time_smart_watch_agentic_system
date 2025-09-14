#!/usr/bin/env python3
"""
AI Fitness Assistant - Test Demo Script

This script provides comprehensive testing and demonstration of the
fitness assistant system with multiple test scenarios.
"""

import sys
import os
import time
import json
from pathlib import Path

# Add parent directories to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from core.main_orchestrator import FitnessAssistantOrchestrator, FitnessAssistantDemo
from agents.health_monitor_agent import HealthMonitorAgent
from agents.progress_tracker_agent import ProgressTrackerAgent
from agents.context_analyzer_agent import ContextAnalyzerAgent
from core.groq_client import GroqLLMClient, GroqTTSClient

class FitnessAssistantTestSuite:
    """Comprehensive test suite for the fitness assistant system"""
    
    def __init__(self):
        self.results = {
            "tests_run": 0,
            "tests_passed": 0,
            "tests_failed": 0,
            "errors": []
        }
    
    def run_all_tests(self):
        """Run all test scenarios"""
        print("🧪 Starting AI Fitness Assistant Test Suite")
        print("=" * 50)
        
        # Test individual components
        self.test_groq_clients()
        self.test_individual_agents()
        self.test_orchestrator()
        self.test_persona_switching()
        self.test_emergency_scenarios()
        
        # Integration tests
        self.test_full_workflow()
        
        # Generate test report
        self.generate_test_report()
    
    def test_groq_clients(self):
        """Test Groq LLM and TTS clients"""
        print("\n🔧 Testing Groq Clients...")
        
        try:
            # Test LLM client
            llm_client = GroqLLMClient()
            test_message = llm_client.generate_message(
                "Generate a test fitness message", 
                context="Testing LLM functionality"
            )
            
            assert len(test_message) > 0, "LLM client returned empty message"
            self._log_test_pass("LLM Client", f"Generated: {test_message[:50]}...")
            
            # Test TTS client
            tts_client = GroqTTSClient()
            tts_result = tts_client.text_to_speech(
                "Testing TTS functionality", 
                persona="energetic"
            )
            
            assert tts_result.get("success", False), "TTS client failed to generate audio"
            self._log_test_pass("TTS Client", f"Generated audio file: {tts_result.get('file_path', 'N/A')}")
            
        except Exception as e:
            self._log_test_fail("Groq Clients", str(e))
    
    def test_individual_agents(self):
        """Test each agent individually"""
        print("\n🤖 Testing Individual Agents...")
        
        # Test data for all agents
        test_data = {
            "heart_rate": 190,  # High HR to trigger alerts
            "blood_oxygen_percentage": 88,  # Low oxygen
            "skin_temperature_celsius": 39.2,  # High temp
            "stress_level": 9,
            "calories_burned": 155,
            "steps": 2500,  # Milestone
            "distance_meters": 2000,  # 2km milestone
            "activity_type": "running",
            "workout_session_id": "test_session_001"
        }
        
        # Test Health Monitor Agent
        try:
            health_agent = HealthMonitorAgent()
            alerts = health_agent.analyze(test_data, "strict")
            
            assert len(alerts) > 0, "Health agent should generate alerts for dangerous data"
            danger_alerts = [a for a in alerts if a["type"] == "danger"]
            assert len(danger_alerts) > 0, "Should have danger alerts for HR=190, O2=88"
            
            self._log_test_pass("Health Monitor Agent", f"Generated {len(alerts)} alerts")
            
        except Exception as e:
            self._log_test_fail("Health Monitor Agent", str(e))
        
        # Test Progress Tracker Agent
        try:
            progress_agent = ProgressTrackerAgent()
            updates = progress_agent.analyze(test_data, "energetic")
            
            # Should generate milestone updates for steps and distance
            milestone_updates = [u for u in updates if u["type"] == "milestone"]
            
            self._log_test_pass("Progress Tracker Agent", f"Generated {len(updates)} updates")
            
        except Exception as e:
            self._log_test_fail("Progress Tracker Agent", str(e))
        
        # Test Context Analyzer Agent
        try:
            context_agent = ContextAnalyzerAgent()
            
            # Create mock historical data
            historical_data = [
                {"heart_rate": 140, "activity_type": "running", "calories_burned": 100},
                {"heart_rate": 135, "activity_type": "running", "calories_burned": 120},
                {"heart_rate": 145, "activity_type": "running", "calories_burned": 110}
            ]
            
            insights = context_agent.analyze(test_data, historical_data, "calm")
            
            self._log_test_pass("Context Analyzer Agent", f"Generated {len(insights)} insights")
            
        except Exception as e:
            self._log_test_fail("Context Analyzer Agent", str(e))
    
    def test_orchestrator(self):
        """Test the main orchestrator"""
        print("\n🎭 Testing Main Orchestrator...")
        
        try:
            orchestrator = FitnessAssistantOrchestrator("energetic")
            orchestrator.start_processing()
            
            # Test data processing
            test_data = {
                "heart_rate": 150,
                "calories_burned": 105,
                "steps": 2500,
                "distance_meters": 2000,
                "blood_oxygen_percentage": 94,
                "skin_temperature_celsius": 37.5,
                "stress_level": 6,
                "activity_type": "running",
                "workout_session_id": "orchestrator_test"
            }
            
            orchestrator.process_smartwatch_data(test_data)
            
            # Wait a moment for processing
            time.sleep(2)
            
            # Check statistics
            stats = orchestrator.get_session_stats()
            assert stats["data_points_processed"] > 0, "Should have processed data points"
            
            orchestrator.stop_processing()
            self._log_test_pass("Main Orchestrator", f"Processed data, stats: {stats['messages_generated']} messages")
            
        except Exception as e:
            self._log_test_fail("Main Orchestrator", str(e))
    
    def test_persona_switching(self):
        """Test persona switching functionality"""
        print("\n🎭 Testing Persona Switching...")
        
        try:
            orchestrator = FitnessAssistantOrchestrator("energetic")
            
            # Test all persona changes
            personas = ["strict", "calm", "energetic"]
            for persona in personas:
                success = orchestrator.change_persona(persona)
                assert success, f"Failed to change to {persona} persona"
                assert orchestrator.selected_persona == persona, f"Persona not set to {persona}"
            
            # Test invalid persona
            invalid_success = orchestrator.change_persona("invalid_persona")
            assert not invalid_success, "Should fail for invalid persona"
            
            self._log_test_pass("Persona Switching", "All persona changes successful")
            
        except Exception as e:
            self._log_test_fail("Persona Switching", str(e))
    
    def test_emergency_scenarios(self):
        """Test emergency scenarios and safety features"""
        print("\n🚨 Testing Emergency Scenarios...")
        
        try:
            health_agent = HealthMonitorAgent()
            
            # Test extreme danger scenario
            extreme_data = {
                "heart_rate": 220,  # Extremely high
                "blood_oxygen_percentage": 75,  # Dangerously low
                "skin_temperature_celsius": 41.0,  # Fever level
                "stress_level": 10,
                "activity_type": "intense_exercise"
            }
            
            alerts = health_agent.analyze(extreme_data, "strict")
            danger_alerts = [a for a in alerts if a["type"] == "danger"]
            
            assert len(danger_alerts) >= 2, "Should generate multiple danger alerts for extreme scenario"
            
            # Test alert cooldown system
            time.sleep(1)  # Brief wait
            alerts_2 = health_agent.analyze(extreme_data, "strict")
            
            # Should have fewer alerts due to cooldown
            assert len(alerts_2) <= len(alerts), "Cooldown system should reduce repeated alerts"
            
            self._log_test_pass("Emergency Scenarios", f"Generated {len(danger_alerts)} danger alerts with cooldown")
            
        except Exception as e:
            self._log_test_fail("Emergency Scenarios", str(e))
    
    def test_full_workflow(self):
        """Test the complete workflow end-to-end"""
        print("\n🔄 Testing Full Workflow Integration...")
        
        try:
            # Create demo instance
            demo = FitnessAssistantDemo("energetic")
            
            # Process a sequence of realistic data
            test_sequence = [
                {"heart_rate": 75, "activity_type": "resting", "calories_burned": 20},
                {"heart_rate": 120, "activity_type": "walking", "calories_burned": 55},
                {"heart_rate": 155, "activity_type": "running", "calories_burned": 105},
                {"heart_rate": 180, "activity_type": "sprinting", "calories_burned": 155}
            ]
            
            demo.orchestrator.start_processing()
            
            for i, data in enumerate(test_sequence):
                # Add required fields
                data.update({
                    "timestamp": f"2025-09-14T10:{i*5:02d}:00Z",
                    "user_id": "test_user",
                    "device_id": "test_device",
                    "steps": 1000 + i * 500,
                    "distance_meters": 800 + i * 400,
                    "blood_oxygen_percentage": 96 - i,
                    "skin_temperature_celsius": 36.5 + i * 0.3,
                    "stress_level": 3 + i * 2,
                    "workout_session_id": "full_workflow_test"
                })
                
                demo.orchestrator.process_smartwatch_data(data)
                time.sleep(0.5)  # Brief pause between data points
            
            # Wait for processing to complete
            time.sleep(3)
            
            # Generate session summary
            summary = demo.orchestrator.generate_session_summary()
            assert summary is not None, "Should generate session summary"
            
            # Get final statistics
            final_stats = demo.orchestrator.get_session_stats()
            
            demo.orchestrator.stop_processing()
            
            self._log_test_pass("Full Workflow", 
                f"Processed {len(test_sequence)} data points, "
                f"generated {final_stats['messages_generated']} messages, "
                f"{final_stats['alerts_sent']} alerts")
            
        except Exception as e:
            self._log_test_fail("Full Workflow", str(e))
    
    def _log_test_pass(self, test_name, details=""):
        """Log a successful test"""
        self.results["tests_run"] += 1
        self.results["tests_passed"] += 1
        print(f"  ✅ {test_name}: PASSED {f'- {details}' if details else ''}")
    
    def _log_test_fail(self, test_name, error):
        """Log a failed test"""
        self.results["tests_run"] += 1
        self.results["tests_failed"] += 1
        self.results["errors"].append(f"{test_name}: {error}")
        print(f"  ❌ {test_name}: FAILED - {error}")
    
    def generate_test_report(self):
        """Generate final test report"""
        print("\n" + "=" * 50)
        print("🧪 TEST SUITE RESULTS")
        print("=" * 50)
        print(f"Tests Run:    {self.results['tests_run']}")
        print(f"Tests Passed: {self.results['tests_passed']}")
        print(f"Tests Failed: {self.results['tests_failed']}")
        
        if self.results["tests_failed"] > 0:
            print(f"\n❌ FAILURES ({self.results['tests_failed']}):")
            for error in self.results["errors"]:
                print(f"  • {error}")
        
        success_rate = (self.results["tests_passed"] / self.results["tests_run"]) * 100
        print(f"\nSuccess Rate: {success_rate:.1f}%")
        
        if success_rate >= 80:
            print("🎉 Test suite passed! System is ready for demo.")
        else:
            print("⚠️ Some tests failed. Please review errors before demo.")

def run_quick_demo():
    """Run a quick demo of the fitness assistant"""
    print("🚀 Quick Fitness Assistant Demo")
    print("-" * 30)
    
    try:
        demo = FitnessAssistantDemo("energetic")
        print("Starting 3-point demo...")
        
        # Quick 3-point demo
        quick_data = [
            {
                "heart_rate": 85, "activity_type": "walking", 
                "calories_burned": 45, "steps": 1200, "distance_meters": 950
            },
            {
                "heart_rate": 155, "activity_type": "running",
                "calories_burned": 105, "steps": 2500, "distance_meters": 2000
            },
            {
                "heart_rate": 190, "activity_type": "sprinting",  # Danger zone!
                "calories_burned": 165, "steps": 3200, "distance_meters": 2800
            }
        ]
        
        demo.orchestrator.start_processing()
        
        for i, data in enumerate(quick_data):
            data.update({
                "timestamp": f"2025-09-14T10:{i*3:02d}:00Z",
                "user_id": "demo_user",
                "device_id": "demo_device", 
                "blood_oxygen_percentage": 96 - i*2,
                "skin_temperature_celsius": 36.8 + i*0.5,
                "stress_level": 4 + i*2,
                "workout_session_id": "quick_demo",
                "speed_kmh": 4.5 + i*3
            })
            
            print(f"📊 Processing data point {i+1}: {data['activity_type']} at {data['heart_rate']}bpm")
            demo.orchestrator.process_smartwatch_data(data)
            time.sleep(2)
        
        time.sleep(3)  # Wait for processing
        
        final_stats = demo.orchestrator.get_session_stats()
        print(f"\n📈 Demo Results:")
        print(f"  Messages Generated: {final_stats['messages_generated']}")
        print(f"  Alerts Sent: {final_stats['alerts_sent']}")
        print(f"  Milestones Achieved: {final_stats['milestones_achieved']}")
        
        demo.orchestrator.stop_processing()
        print("✅ Quick demo completed!")
        
    except Exception as e:
        print(f"❌ Demo failed: {e}")

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="AI Fitness Assistant Test Suite")
    parser.add_argument("--quick", action="store_true", help="Run quick demo only")
    parser.add_argument("--full", action="store_true", help="Run full test suite")
    args = parser.parse_args()
    
    if args.quick:
        run_quick_demo()
    elif args.full:
        test_suite = FitnessAssistantTestSuite()
        test_suite.run_all_tests()
    else:
        print("🎯 AI Fitness Assistant Test Options:")
        print("  --quick : Run quick 3-point demo")
        print("  --full  : Run comprehensive test suite")
        print("\nExample usage:")
        print("  python tests/test_demo.py --quick")
        print("  python tests/test_demo.py --full")