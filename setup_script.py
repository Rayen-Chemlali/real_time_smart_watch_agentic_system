#!/usr/bin/env python3
"""
AI Fitness Assistant - Setup Script

This script helps set up the project structure and run initial tests.
"""

import os
import sys
from pathlib import Path

def create_directory_structure():
    """Create the required directory structure"""
    directories = [
        "config",
        "agents", 
        "core",
        "server",
        "data",
        "simulation", 
        "docs",
        "audio_outputs",
        "tests",
        "logs"
    ]
    
    print("📁 Creating directory structure...")
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"  ✓ {directory}/")
    
    # Create __init__.py files
    init_dirs = ["agents", "core", "server", "simulation", "tests"]
    for directory in init_dirs:
        init_file = Path(directory) / "__init__.py"
        if not init_file.exists():
            init_file.touch()
    
    print("✅ Directory structure created!")

def check_dependencies():
    """Check if required dependencies are installed"""
    print("\n🔍 Checking dependencies...")
    
    required_packages = [
        "groq",
        "websockets", 
        "asyncio",
        "pathlib",
        "statistics"
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"  ✓ {package}")
        except ImportError:
            print(f"  ❌ {package} - MISSING")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n⚠️ Missing packages: {', '.join(missing_packages)}")
        print("Run: pip install -r requirements.txt")
        return False
    else:
        print("✅ All dependencies installed!")
        return True

def run_quick_test():
    """Run a quick test to verify setup"""
    print("\n🧪 Running quick setup test...")
    
    try:
        # Test imports
        from core.groq_client import GroqLLMClient
        print("  ✓ Core modules imported")
        
        # Test LLM client
        client = GroqLLMClient()
        test_message = client.generate_message("Hello", "Test context")
        if test_message and len(test_message) > 0:
            print("  ✓ Groq LLM client working")
        else:
            print("  ❌ Groq LLM client failed")
            return False
        
        print("✅ Quick test passed!")
        return True
        
    except Exception as e:
        print(f"  ❌ Test failed: {e}")
        return False

def main():
    """Main setup function"""
    print("AI Fitness Assistant Setup")
    print("=" * 40)
    
    # Create directories
    create_directory_structure()
    
    # Setup environment file
    env_ok = setup_environment_file()
    
    # Check dependencies
    deps_ok = check_dependencies()
    
    if not deps_ok:
        print("\nSetup incomplete - install dependencies first")
        return False
    
    if not env_ok:
        print("\nWARNING: Environment configuration incomplete")
        print("Please update your .env file with proper API keys")
    
    # Run quick test only if environment is configured
    if env_ok:
        test_ok = run_quick_test()
        
        if test_ok:
            print("\nSetup completed successfully!")
            print("\nNext steps:")
            print("  1. Run full demo: python core/main_orchestrator.py")
            print("  2. Run WebSocket server: python server/websocket_server.py")
            print("  3. Run tests: python tests/test_demo.py --quick")
            print("  4. View workflow diagram: Use PlantUML with docs/plantuml_workflow.txt")
            return True
        else:
            print("\nSetup failed - check error messages above")
            return False
    else:
        print("\nSetup partially complete")
        print("Update .env file with your Groq API key, then run tests")
        return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)