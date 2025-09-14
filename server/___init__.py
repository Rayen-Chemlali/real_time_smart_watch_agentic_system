"""
AI Fitness Assistant Server Module

This module contains the WebSocket server implementation for
real-time communication with smartwatch devices.
"""

from .websocket_server import FitnessWebSocketServer, FitnessWebSocketClient

__all__ = [
    'FitnessWebSocketServer',
    'FitnessWebSocketClient'
]