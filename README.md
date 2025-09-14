# AI Fitness Assistant - Hackathon Demo

A real-time AI fitness coaching system that analyzes smartwatch data and provides personalized audio feedback through different AI personas.

## System Overview

This fitness assistant uses multiple AI agents to provide real-time health monitoring, progress tracking, and contextual coaching during workouts. The system receives biometric data from smartwatch devices and responds with personalized audio messages in different personas.

### Key Features

- **Real-time Health Monitoring**: Detects dangerous conditions (high HR, low oxygen, overheating)
- **Progress Tracking**: Celebrates milestones and provides regular updates
- **Context Awareness**: Compares performance with historical data and workout patterns
- **Multiple Personas**: Choose from Strict, Calm, or Energetic coaching styles
- **Audio Feedback**: Text-to-speech with emotion matching the selected persona
- **WebSocket Integration**: Real-time data streaming and processing

## Architecture

### Data Flow Workflow

```
Smartwatch Data → WebSocket Server → Data Processing → AI Agents → Persona Injection → TTS → Audio Output
```

### Core Components

#### 1. **Data Sources**
- **Smartwatch**: Real-time biometric data (HR, steps, calories, oxygen, temperature)
- **User Preferences**: Selected persona, fitness goals, notification settings
- **Historical Data**: Past workouts for contextual comparison

#### 2. **Processing Layer**
- **WebSocket Server**: Handles real-time data streaming from devices
- **Data Validator**: Ensures data integrity and filters outliers
- **Data Processor**: Normalizes data and calculates derived metrics

#### 3. **AI Agents Layer**
- **Health Monitor Agent**: Safety monitoring and emergency alerts
- **Progress Tracker Agent**: Milestone detection and motivation
- **Context Analyzer Agent**: Historical comparison and pattern analysis

#### 4. **Intelligence Layer**
- **Persona Injector**: Applies personality traits to messages
- **Message Generator**: Creates contextually appropriate communications

#### 5. **Output Layer**
- **Text-to-Speech Engine**: Converts text to emotional audio (Groq TTS)
- **Audio Output**: Plays personalized messages to user

### AI Agents Detailed Functions

#### Health Monitor Agent
**Purpose**: Real-time safety monitoring and alert generation

**Key Responsibilities**:
- Monitor heart rate (50-185 BPM safe range)
- Track blood oxygen (>90% safe threshold)  
- Watch temperature (<39°C safe threshold)
- Assess stress levels (1-10 scale)
- Generate immediate safety alerts
- Implement alert cooldown system to prevent spam

**Alert Cooldowns**:
- High heart rate: 30 seconds
- Low oxygen: 45 seconds  
- High temperature: 2 minutes
- High stress: 3 minutes

#### Progress Tracker Agent
**Purpose**: Motivation through progress updates and milestone celebrations

**Key Responsibilities**:
- Regular progress updates (every 4 minutes)
- Milestone detection and celebration
- Session tracking and statistics
- Performance encouragement

**Milestones**:
- Calories: 50, 100, 150, 200, 300, 500, 750, 1000
- Steps: 1000, 2500, 5000, 7500, 10000, 15000, 20000
- Distance: 1km, 2km, 5km, 10km, 15km

#### Context Analyzer Agent
**Purpose**: Intelligent insights based on workout context and history

**Key Responsibilities**:
- Historical performance comparison
- Activity transition detection (walking → running → sprinting)
- Workout pattern analysis
- Time-based contextual insights
- Consistency pattern recognition

### Persona System

#### Available Personas

1. **Strict Persona**
   - **Tone**: Authoritative and demanding
   - **Vocabulary**: "must", "should", "focus", "discipline", "push harder"
   - **Voice**: Lower pitch (0.8), faster speed (1.1), strong emphasis
   - **Example**: "Focus! You must maintain your heart rate above 140 BPM!"

2. **Calm Persona**
   - **Tone**: Soothing and supportive
   - **Vocabulary**: "gently", "breathe", "mindfully", "peacefully", "take your time"
   - **Voice**: Normal pitch (1.0), slower speed (0.9), soft emphasis
   - **Example**: "Breathe deeply and know that you're doing wonderfully at 135 BPM."

3. **Energetic Persona**
   - **Tone**: Enthusiastic and cheerleading
   - **Vocabulary**: "amazing", "incredible", "crushing it", "fantastic", "WOW"
   - **Voice**: Higher pitch (1.2), faster speed (1.2), excited emphasis
   - **Example**: "WOW! You're absolutely crushing it with 150 calories burned! 🔥"

## Data Schema

### Smartwatch Data Fields
```json
{
  "timestamp": "2025-09-14T10:15:00Z",
  "user_id": "user_123",
  "device_id": "smartwatch_001", 
  "heart_rate": 162,
  "calories_burned": 95,
  "steps": 1680,
  "distance_meters": 1420,
  "speed_kmh": 12.1,
  "blood_oxygen_percentage": 93,
  "skin_temperature_celsius": 37.8,
  "stress_level": 8,
  "activity_type": "intense_running",
  "workout_session_id": "workout_001"
}
```

## Setup Instructions

### Prerequisites
```bash
pip install -r requirements.txt
```

### Required Dependencies
- `groq`: For LLM and TTS services
- `websockets`: For real-time communication
- `asyncio`: For asynchronous processing
- `pathlib`: For file handling
- `statistics`: For data analysis

### Environment Setup

1. **Install Dependencies**:
   ```bash
   pip install groq websockets asyncio pathlib statistics
   ```

2. **Configure Groq API**:
   - The Groq API key is already embedded in `groq_client.py`
   - For production, move to environment variables

3. **Create Directories**:
   ```bash
   mkdir -p audio_outputs
   mkdir -p data
   mkdir -p logs
   ```

## Running the Demo

### Method 1: Complete Demo (Recommended)
```bash
python core/main_orchestrator.py
```
This runs the full demo with:
- Simulated smartwatch data (5 data points)
- All three personas demonstration
- Complete message processing
- Audio file generation
- Statistics reporting

### Method 2: WebSocket Server
```bash
# Terminal 1: Start server
python server/websocket_server.py

# Terminal 2: Start client (optional)
python server/websocket_server.py client
```

### Method 3: Individual Agent Testing
```bash
# Test Health Monitor
python agents/health_monitor_agent.py

# Test Progress Tracker  
python agents/progress_tracker_agent.py

# Test Context Analyzer
python agents/context_analyzer_agent.py
```

## Demo Features

### Simulated Smartwatch Data
The demo uses realistic progression:
1. **Resting** (72 BPM, minimal activity)
2. **Walking** (85 BPM, light movement) 
3. **Running** (135 BPM, moderate intensity)
4. **Intense Running** (165 BPM, high intensity)
5. **Sprinting** (190 BPM, **DANGER ZONE** - triggers alerts)

### Expected Demo Output
- Health alerts when HR exceeds 185 BPM
- Progress updates every few minutes
- Milestone celebrations (calories, steps, distance)
- Contextual insights about performance
- Audio files generated in `audio_outputs/` directory

## Real-World Data Sources (Production)

### For Production Implementation

#### Primary Options:
1. **Fitbit Web API**
   - Real-time data access
   - Comprehensive health metrics
   - OAuth 2.0 authentication
   - API Rate Limits: 150 requests/hour

2. **Apple HealthKit** (iOS)
   - Native iOS integration
   - Real-time health data streaming
   - Privacy-focused design
   - Requires iOS app development

3. **Google Fit API**
   - Cross-platform support (Android/iOS/Web)
   - Activity recognition
   - REST and SDK APIs
   - Free tier available

#### Alternative Sources:
4. **Samsung Health API**
   - Samsung device integration
   - Comprehensive health data
   - SDK available for developers

5. **Garmin Connect IQ**
   - Garmin device integration
   - Developer platform for custom apps
   - Advanced sports metrics

6. **Polar API**
   - Professional sports data
   - Heart rate variability
   - Training load metrics

### API Integration Examples

#### Fitbit Web API (Recommended for Hackathon)
```python
import requests

# Example endpoint
url = "https://api.fitbit.com/1/user/-/activities/heart/date/today/1d/1min.json"
headers = {"Authorization": "Bearer YOUR_ACCESS_TOKEN"}
response = requests.get(url, headers=headers)
data = response.json()
```

#### Google Fit API
```python
from googleapiclient.discovery import build

# Example data request
service = build('fitness', 'v1', credentials=creds)
data_sources = service.users().dataSources().list(userId='me').execute()
```

## Technical Architecture

### Message Processing Flow
1. **Data Ingestion**: WebSocket receives smartwatch data
2. **Validation**: Data validator checks integrity and filters outliers
3. **Agent Processing**: All three agents analyze data simultaneously
4. **Priority Queue**: Messages sorted by urgency (danger > milestone > progress)
5. **Persona Injection**: Selected persona applied to all messages
6. **TTS Generation**: Groq converts text to emotional audio
7. **Output Delivery**: Audio played to user with appropriate timing

### Cooldown System
- Prevents message spam during continuous alerts
- Different cooldown periods for different alert types
- Prioritizes safety alerts over motivational messages

### Session Management
- Tracks workout session from start to finish
- Maintains milestone achievement state
- Generates comprehensive session summaries

## Customization Options

### Adding New Personas
1. Add persona configuration in `groq_client.py`
2. Define voice parameters (pitch, speed, emphasis)
3. Create vocabulary and tone guidelines
4. Test with sample messages

### Modifying Alert Thresholds
Edit thresholds in `health_monitor_agent.py`:
```python
self.danger_thresholds = {
    "heart_rate_max": 185,  # Adjust as needed
    "blood_oxygen_min": 90,
    "temperature_max": 39.0,
    "stress_level_max": 9
}
```

### Adding New Milestones
Modify milestone arrays in `progress_tracker_agent.py`:
```python
self.milestones = {
    "calories": [50, 100, 150, 200, 300, 500],  # Add new values
    "steps": [1000, 2500, 5000, 7500, 10000],
    "distance": [1000, 2000, 5000, 10000]  # in meters
}
```

## Demo Status & Limitations

### Current Demo Status
⚠️ **This is currently a DEMO implementation for hackathon purposes**

**Demo Features Working**:
- ✅ Simulated smartwatch data processing
- ✅ All three AI agents functioning
- ✅ Persona system with voice customization
- ✅ Real-time message generation
- ✅ Audio file creation (Groq TTS)
- ✅ WebSocket server/client simulation
- ✅ Complete workflow demonstration

**Production Requirements**:
- 🔄 Real smartwatch API integration
- 🔄 User authentication system
- 🔄 Data persistence (database)
- 🔄 Mobile app integration
- 🔄 Cloud deployment
- 🔄 Advanced audio playback system

### Known Demo Limitations
1. **Simulated Data Only**: Uses pre-defined sample data
2. **No Audio Playback**: Generates audio files but doesn't play them automatically
3. **No Persistence**: Data not saved between sessions
4. **Single User**: No multi-user support
5. **Basic Error Handling**: Limited production-grade error management

## Troubleshooting

### Common Issues

1. **Audio Files Not Generated**
   - Check Groq API key configuration
   - Verify `audio_outputs` directory exists
   - Check network connectivity

2. **WebSocket Connection Failed**
   - Ensure port 8765 is available
   - Check firewall settings
   - Verify server is running before client connection

3. **Agent Messages Not Appearing**
   - Check message queue processing
   - Verify alert cooldown periods
   - Ensure data meets threshold conditions

### Debug Mode
Enable debug logging by modifying the orchestrator:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Contributing

For hackathon development:
1. Fork the repository
2. Create feature branches
3. Test with demo data
4. Submit with clear documentation
5. Include production roadmap

## License

This project is developed for hackathon purposes. Check with organizers for commercial usage rights.

---

**Note**: This system prioritizes user safety and well-being. All health monitoring features include appropriate safeguards and encourage users to consult healthcare professionals for serious concerns.