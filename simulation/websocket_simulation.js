// WebSocket Server for Smartwatch Data Simulation
const WebSocket = require('ws');
const fs = require('fs');

// Sample data (you can load from the JSON file)
const sampleData = [
  {
    "timestamp": "2025-09-14T10:00:00Z",
    "user_id": "user_123",
    "device_id": "smartwatch_001",
    "heart_rate": 72,
    "calories_burned": 45,
    "steps": 1250,
    "distance_meters": 980,
    "speed_kmh": 0,
    "blood_oxygen_percentage": 98,
    "skin_temperature_celsius": 36.2,
    "stress_level": 2,
    "activity_type": "resting",
    "workout_session_id": null
  },
  // Add more sample data here...
];

class SmartwatchSimulator {
  constructor(port = 8080) {
    this.port = port;
    this.wss = null;
    this.dataIndex = 0;
    this.isSimulating = false;
  }

  start() {
    this.wss = new WebSocket.Server({ port: this.port });
    
    this.wss.on('connection', (ws) => {
      console.log('Client connected to smartwatch simulator');
      
      ws.on('message', (message) => {
        const data = JSON.parse(message);
        this.handleClientMessage(ws, data);
      });
      
      ws.on('close', () => {
        console.log('Client disconnected from smartwatch simulator');
        this.stopSimulation();
      });
    });
    
    console.log(`Smartwatch simulator running on port ${this.port}`);
  }

  handleClientMessage(ws, data) {
    switch(data.action) {
      case 'start_simulation':
        this.startSimulation(ws, data.interval || 5000);
        break;
      case 'stop_simulation':
        this.stopSimulation();
        break;
      case 'set_workout_type':
        this.adjustDataForWorkoutType(data.workout_type);
        break;
    }
  }

  startSimulation(ws, interval) {
    if (this.isSimulating) return;
    
    this.isSimulating = true;
    console.log('Starting smartwatch data simulation...');
    
    this.simulationInterval = setInterval(() => {
      if (!this.isSimulating) return;
      
      const currentData = this.generateRealtimeData();
      ws.send(JSON.stringify(currentData));
      
      this.dataIndex = (this.dataIndex + 1) % sampleData.length;
    }, interval);
  }

  stopSimulation() {
    this.isSimulating = false;
    if (this.simulationInterval) {
      clearInterval(this.simulationInterval);
    }
    console.log('Simulation stopped');
  }

  generateRealtimeData() {
    const baseData = sampleData[this.dataIndex];
    const now = new Date();
    
    // Add some realistic variations
    const heartRateVariation = Math.random() * 10 - 5; // ±5 bpm
    const tempVariation = Math.random() * 0.4 - 0.2; // ±0.2°C
    
    return {
      ...baseData,
      timestamp: now.toISOString(),
      heart_rate: Math.max(50, Math.min(200, baseData.heart_rate + heartRateVariation)),
      skin_temperature_celsius: baseData.skin_temperature_celsius + tempVariation,
      calories_burned: baseData.calories_burned + Math.floor(Math.random() * 3),
      steps: baseData.steps + Math.floor(Math.random() * 15),
      distance_meters: baseData.distance_meters + Math.floor(Math.random() * 25)
    };
  }

  adjustDataForWorkoutType(workoutType) {
    // Modify base data based on workout type
    console.log(`Adjusting simulation for workout type: ${workoutType}`);
  }
}

// Client example for connecting to the simulator
class FitnessAssistantClient {
  constructor(serverUrl = 'ws://localhost:8080') {
    this.serverUrl = serverUrl;
    this.ws = null;
  }

  connect() {
    this.ws = new WebSocket(this.serverUrl);
    
    this.ws.on('open', () => {
      console.log('Connected to smartwatch simulator');
      // Start receiving data
      this.ws.send(JSON.stringify({
        action: 'start_simulation',
        interval: 3000 // Every 3 seconds
      }));
    });
    
    this.ws.on('message', (data) => {
      const smartwatchData = JSON.parse(data);
      this.processIncomingData(smartwatchData);
    });
    
    this.ws.on('close', () => {
      console.log('Disconnected from smartwatch simulator');
    });
  }

  processIncomingData(data) {
    console.log('Received smartwatch data:', data);
    
    // This is where you would send data to your AI agents
    this.sendToHealthMonitor(data);
    this.sendToProgressTracker(data);
    this.sendToContextAnalyzer(data);
  }

  sendToHealthMonitor(data) {
    // Process health-related data
    if (data.heart_rate > 180) {
      console.log('⚠️  High heart rate detected!');
    }
    if (data.blood_oxygen_percentage < 92) {
      console.log('⚠️  Low blood oxygen detected!');
    }
  }

  sendToProgressTracker(data) {
    // Track progress and achievements
    if (data.calories_burned && data.calories_burned % 50 === 0) {
      console.log(`🎉 Milestone: ${data.calories_burned} calories burned!`);
    }
  }

  sendToContextAnalyzer(data) {
    // Analyze context and patterns
    console.log(`Current activity: ${data.activity_type}`);
  }
}

// Usage
if (require.main === module) {
  // Start the simulator server
  const simulator = new SmartwatchSimulator(8080);
  simulator.start();
  
  // Example client connection (uncomment to test)
  /*
  setTimeout(() => {
    const client = new FitnessAssistantClient();
    client.connect();
  }, 1000);
  */
}

module.exports = { SmartwatchSimulator, FitnessAssistantClient };