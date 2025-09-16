#!/usr/bin/env python3
"""
Simplified entry point - starts the Flask API server
"""
import os
import sys

# Add src directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

# Import and run the Flask app
from app import app, socketio

if __name__ == "__main__":
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_ENV') == 'development'

    print("🚀 PDF Simplification Workflow")
    print("===============================")
    print(f"🌐 Server: http://localhost:{port}")
    print(f"📊 API Health: http://localhost:{port}/api/health")
    print(f"🔧 Mode: {'Development' if debug else 'Production'}")
    print("===============================")

    socketio.run(app, host='0.0.0.0', port=port, debug=debug)