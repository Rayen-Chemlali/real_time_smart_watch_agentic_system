# websocket_server.py
import asyncio
import websockets
import json
import time
import threading
from datetime import datetime

from main_orchestrator import FitnessAssistantOrchestrator

class FitnessWebSocketServer:
    def __init__(self, host="localhost", port=8765):
        self.host = host
        self.port = port
        self.clients = set()
        self.orchestrator = FitnessAssistantOrchestrator()
        self.is_running = False
        
        # Sample data for simulation
        self.sample_data = [
            {
                "heart_rate": 72,
                "calories_burned": 45,
                "steps": 1250,
                "distance_meters": 980,
                "speed_kmh": 0,
                "blood_oxygen_percentage": 98,
                "skin_temperature_celsius": 36.2,
                "stress_level": 2,
                "activity_type": "resting"
            },
            {
                "heart_rate": 85,
                "calories_burned": 55,
                "steps": 1380,
                "distance_meters": 1100,
                "speed_kmh": 4.2,
                "blood_oxygen_percentage": 97,
                "skin_temperature_celsius": 36.5,
                "stress_level": 3,
                "activity_type": "walking"
            },
            {
                "heart_rate": 135,
                "calories_burned": 85,
                "steps": 1850,
                "distance_meters": 1450,
                "speed_kmh": 8.5,
                "blood_oxygen_percentage": 95,
                "skin_temperature_celsius": 37.1,
                "stress_level": 6,
                "activity_type": "running"
            },
            {
                "heart_rate": 165,
                "calories_burned": 125,
                "steps": 2400,
                "distance_meters": 1950,
                "speed_kmh": 12.1,
                "blood_oxygen_percentage": 93,
                "skin_temperature_celsius": 37.8,
                "stress_level": 8,
                "activity_type": "intense_running"
            },
            {
                "heart_rate": 190,  # Danger zone
                "calories_burned": 165,
                "steps": 3000,
                "distance_meters": 2500,
                "speed_kmh": 15.2,
                "blood_oxygen_percentage": 89,  # Low oxygen
                "skin_temperature_celsius": 38.5,
                "stress_level": 9,
                "activity_type": "sprinting"
            }
        ]
        
        self.data_index = 0
        self.simulation_active = False
    
    async def register_client(self, websocket, path):
        """Register new client connection"""
        self.clients.add(websocket)
        client_info = f"{websocket.remote_address[0]}:{websocket.remote_address[1]}"
        print(f"✅ Client connected: {client_info}")
        
        # Send welcome message
        welcome_message = {
            "type": "connection",
            "status": "connected",
            "message": "Connected to Fitness Assistant WebSocket Server",
            "available_commands": [
                "start_simulation",
                "stop_simulation", 
                "change_persona",
                "get_stats",
                "emergency_stop"
            ],
            "available_personas": ["strict", "calm", "energetic"]
        }
        
        await websocket.send(json.dumps(welcome_message))
        
        try:
            await self.handle_client_messages(websocket)
        finally:
            self.clients.remove(websocket)
            print(f"❌ Client disconnected: {client_info}")
    
    async def handle_client_messages(self, websocket):
        """Handle messages from clients"""
        async for message in websocket:
            try:
                data = json.loads(message)
                await self.process_client_message(websocket, data)
            except json.JSONDecodeError:
                await self.send_error(websocket, "Invalid JSON format")
            except Exception as e:
                await self.send_error(websocket, f"Error processing message: {str(e)}")
    
    async def process_client_message(self, websocket, data):
        """Process different types of client messages"""
        command = data.get("command", "").lower()
        
        if command == "start_simulation":
            interval = data.get("interval", 3)  # Default 3 seconds
            await self.start_simulation(websocket, interval)
            
        elif command == "stop_simulation":
            await self.stop_simulation(websocket)
            
        elif command == "change_persona":
            persona = data.get("persona", "energetic")
            await self.change_persona(websocket, persona)
            
        elif command == "get_stats":
            await self.send_stats(websocket)
            
        elif command == "emergency_stop":
            await self.emergency_stop(websocket)
            
        elif command == "send_data":
            # Client sending real smartwatch data
            smartwatch_data = data.get("data", {})
            await self.process_smartwatch_data(websocket, smartwatch_data)
            
        else:
            await self.send_error(websocket, f"Unknown command: {command}")
    
    async def start_simulation(self, websocket, interval):
        """Start data simulation"""
        if self.simulation_active:
            await self.send_response(websocket, "error", "Simulation already running")
            return
        
        self.simulation_active = True
        self.orchestrator.start_processing()
        
        await self.send_response(websocket, "success", f"Simulation started with {interval}s interval")
        
        # Start simulation loop
        asyncio.create_task(self.simulation_loop(interval))
    
    async def stop_simulation(self, websocket):
        """Stop data simulation"""
        self.simulation_active = False
        await self.send_response(websocket, "success", "Simulation stopped")
    
    async def change_persona(self, websocket, persona):
        """Change AI persona"""
        success = self.orchestrator.change_persona(persona)
        if success:
            await self.send_response(websocket, "success", f"Persona changed to {persona}")
        else:
            await self.send_error(websocket, f"Invalid persona: {persona}")
    
    async def send_stats(self, websocket):
        """Send current session statistics"""
        stats = self.orchestrator.get_session_stats()
        await websocket.send(json.dumps({
            "type": "stats",
            "data": stats
        }))
    
    async def emergency_stop(self, websocket):
        """Trigger emergency stop"""
        message = self.orchestrator.emergency_stop()
        await self.send_response(websocket, "emergency", message)
        self.simulation_active = False
    
    async def process_smartwatch_data(self, websocket, smartwatch_data):
        """Process real smartwatch data from client"""
        # Add metadata
        smartwatch_data.update({
            "timestamp": datetime.now().isoformat(),
            "user_id": "websocket_user",
            "device_id": "client_device"
        })
        
        # Process through orchestrator
        self.orchestrator.process_smartwatch_data(smartwatch_data)
        
        await self.send_response(websocket, "data_processed", "Smartwatch data processed successfully")
    
    async def simulation_loop(self, interval):
        """Main simulation loop"""
        workout_session_id = f"ws_session_{int(time.time())}"
        
        while self.simulation_active:
            try:
                # Get current sample data
                current_data = self.sample_data[self.data_index % len(self.sample_data)].copy()
                
                # Add metadata
                current_data.update({
                    "timestamp": datetime.now().isoformat(),
                    "user_id": "websocket_simulation",
                    "device_id": "simulator_001",
                    "workout_session_id": workout_session_id
                })
                
                # Add some realistic variations
                current_data["heart_rate"] += int((time.time() % 10) - 5)  # ±5 variation
                current_data["calories_burned"] += self.data_index * 2  # Progressive increase
                current_data["steps"] += self.data_index * 50
                
                # Process data
                self.orchestrator.process_smartwatch_data(current_data)
                
                # Send data to all clients
                await self.broadcast_data(current_data)
                
                # Move to next data point
                self.data_index += 1
                
                # Wait for interval
                await asyncio.sleep(interval)
                
            except Exception as e:
                print(f"❌ Error in simulation loop: {e}")
                self.simulation_active = False
    
    async def broadcast_data(self, data):
        """Broadcast data to all connected clients"""
        if not self.clients:
            return
        
        message = {
            "type": "smartwatch_data",
            "data": data,
            "timestamp": datetime.now().isoformat()
        }
        
        # Send to all clients
        disconnected_clients = []
        for client in self.clients.copy():
            try:
                await client.send(json.dumps(message))
            except websockets.exceptions.ConnectionClosed:
                disconnected_clients.append(client)
            except Exception as e:
                print(f"❌ Error broadcasting to client: {e}")
                disconnected_clients.append(client)
        
        # Clean up disconnected clients
        for client in disconnected_clients:
            self.clients.discard(client)
    
    async def send_response(self, websocket, status, message):
        """Send response to specific client"""
        response = {
            "type": "response",
            "status": status,
            "message": message,
            "timestamp": datetime.now().isoformat()
        }
        await websocket.send(json.dumps(response))
    
    async def send_error(self, websocket, error_message):
        """Send error response to client"""
        await self.send_response(websocket, "error", error_message)
    
    def start_server(self):
        """Start the WebSocket server"""
        print(f"🚀 Starting Fitness Assistant WebSocket Server on {self.host}:{self.port}")
        
        start_server = websockets.serve(
            self.register_client,
            self.host,
            self.port,
            ping_interval=20,
            ping_timeout=10
        )
        
        # Start the server
        loop = asyncio.get_event_loop()
        loop.run_until_complete(start_server)
        
        print(f"✅ WebSocket server running on ws://{self.host}:{self.port}")
        print("📡 Waiting for client connections...")
        
        try:
            loop.run_forever()
        except KeyboardInterrupt:
            print("\n🛑 Server stopped by user")
        finally:
            self.orchestrator.stop_processing()

# WebSocket Client example
class FitnessWebSocketClient:
    def __init__(self, uri="ws://localhost:8765"):
        self.uri = uri
        self.websocket = None
        self.is_connected = False
    
    async def connect(self):
        """Connect to WebSocket server"""
        try:
            self.websocket = await websockets.connect(self.uri)
            self.is_connected = True
            print(f"✅ Connected to {self.uri}")
            
            # Listen for messages
            await self.listen_for_messages()
            
        except Exception as e:
            print(f"❌ Connection failed: {e}")
            self.is_connected = False
    
    async def listen_for_messages(self):
        """Listen for messages from server"""
        try:
            async for message in self.websocket:
                data = json.loads(message)
                await self.handle_server_message(data)
        except websockets.exceptions.ConnectionClosed:
            print("❌ Connection closed by server")
            self.is_connected = False
        except Exception as e:
            print(f"❌ Error listening for messages: {e}")
            self.is_connected = False
    
    async def handle_server_message(self, data):
        """Handle messages from server"""
        message_type = data.get("type", "unknown")
        
        if message_type == "connection":
            print(f"🎉 {data.get('message', 'Connected')}")
            print(f"📋 Available commands: {data.get('available_commands', [])}")
            
        elif message_type == "smartwatch_data":
            smartwatch_data = data.get("data", {})
            print(f"📊 Received data: HR={smartwatch_data.get('heart_rate')}bpm, "
                  f"Activity={smartwatch_data.get('activity_type', 'unknown')}")
            
        elif message_type == "response":
            status = data.get("status", "unknown")
            message = data.get("message", "")
            print(f"📝 Server response [{status}]: {message}")
            
        elif message_type == "stats":
            stats = data.get("data", {})
            print(f"📊 Session Stats: {stats}")
            
        else:
            print(f"📨 Received: {data}")
    
    async def send_command(self, command, **kwargs):
        """Send command to server"""
        if not self.is_connected or not self.websocket:
            print("❌ Not connected to server")
            return
        
        message = {"command": command, **kwargs}
        await self.websocket.send(json.dumps(message))
    
    async def disconnect(self):
        """Disconnect from server"""
        if self.websocket:
            await self.websocket.close()
        self.is_connected = False
        print("👋 Disconnected from server")

# Usage examples
async def client_demo():
    """Demo client that connects and interacts with server"""
    client = FitnessWebSocketClient()
    
    try:
        await client.connect()
        
        # Start simulation
        await client.send_command("start_simulation", interval=2)
        await asyncio.sleep(10)
        
        # Change persona
        await client.send_command("change_persona", persona="strict")
        await asyncio.sleep(5)
        
        # Get stats
        await client.send_command("get_stats")
        await asyncio.sleep(2)
        
        # Stop simulation
        await client.send_command("stop_simulation")
        
    except KeyboardInterrupt:
        print("\n🛑 Client demo interrupted")
    finally:
        await client.disconnect()

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "client":
        # Run client demo
        print("🔗 Starting WebSocket Client Demo")
        asyncio.run(client_demo())
    else:
        # Run server
        server = FitnessWebSocketServer()
        server.start_server()