# groq_client.py
import os
from pathlib import Path
from groq import Groq
import json
import time
from dotenv import load_dotenv

class GroqLLMClient:
    def __init__(self):
        # Load environment variables from .env file
        load_dotenv()

        # Get API key from environment
        self.api_key = os.getenv("GROQ_API_KEY")

        if not self.api_key:
            raise ValueError("Missing GROQ_API_KEY in .env file")
        self.client = Groq()
        self.model = "openai/gpt-oss-120b"
        
    def generate_message(self, prompt, context=None, max_tokens=100):
        """Generate a message using Groq LLM"""
        try:
            full_prompt = prompt
            if context:
                full_prompt = f"Context: {context}\n\nPrompt: {prompt}"
            
            completion = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a fitness coach AI assistant. Generate concise, motivational, and contextually appropriate messages for fitness enthusiasts. Keep responses under 50 words."
                    },
                    {
                        "role": "user",
                        "content": full_prompt
                    }
                ],
                max_tokens=max_tokens,
                temperature=0.7,
                top_p=1,
                stream=False,
                stop=None,
            )
            
            return completion.choices[0].message.content.strip()
        
        except Exception as e:
            print(f"Error generating message with Groq: {e}")
            return "Keep going! You're doing great!"

class GroqTTSClient:
    def __init__(self):
        # Load environment variables from .env file
        load_dotenv()

        # Get API key from environment
        self.api_key = os.getenv("GROQ_API_KEY")

        if not self.api_key:
            raise ValueError("Missing GROQ_API_KEY in .env file")
        self.client = Groq()
        
        # Available voices for different personas
        self.voices = {
            "strict": "James-PlayAI",      # Male authoritative voice
            "calm": "Aaliyah-PlayAI",      # Female soothing voice
            "energetic": "Michael-PlayAI"   # Male enthusiastic voice
        }
    
    def text_to_speech(self, text, persona="energetic", output_filename=None):
        """Convert text to speech using Groq TTS"""
        try:
            if not output_filename:
                timestamp = int(time.time())
                output_filename = f"speech_{timestamp}.wav"
            
            speech_file_path = Path(__file__).parent / output_filename
            
            # Select voice based on persona
            voice = self.voices.get(persona, "Aaliyah-PlayAI")
            
            response = self.client.audio.speech.create(
                model="playai-tts",
                voice=voice,
                response_format="wav",
                input=text,
            )
            
            response.stream_to_file(speech_file_path)
            
            return {
                "success": True,
                "file_path": str(speech_file_path),
                "persona": persona,
                "voice": voice,
                "text": text
            }
            
        except Exception as e:
            print(f"Error generating TTS with Groq: {e}")
            return {
                "success": False,
                "error": str(e),
                "text": text
            }
    
    def generate_speech_with_emotion(self, text, persona, emotion_level="medium"):
        """Generate speech with emotional adjustments based on persona"""
        
        # Modify text based on emotion level and persona
        if persona == "strict" and emotion_level == "high":
            text = f"ATTENTION! {text}"
        elif persona == "calm" and emotion_level == "high":
            text = f"Please take note: {text}"
        elif persona == "energetic" and emotion_level == "high":
            text = f"WOW! {text} Let's GO!"
        
        return self.text_to_speech(text, persona)

# Usage example and testing
if __name__ == "__main__":
    # Test LLM client
    llm_client = GroqLLMClient()
    test_message = llm_client.generate_message(
        "The user's heart rate is 180 BPM during their workout. Generate a motivational safety message.",
        context="User is running, heart rate elevated but in danger zone"
    )
    print("Generated message:", test_message)
    
    # Test TTS client
    tts_client = GroqTTSClient()
    result = tts_client.text_to_speech(
        text=test_message,
        persona="energetic",
        output_filename="test_speech.wav"
    )
    print("TTS result:", result)