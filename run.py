#!/usr/bin/env python3
"""
Run script for the Grammar & Paraphrasing Tool.

Note: Make sure you are in the 'grammar-tool' conda environment before running:
    conda activate grammar-tool
"""
import argparse
import os
import subprocess
import sys
import time
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

def start_api():
    """Start the FastAPI backend."""
    logger.info("Starting FastAPI backend...")
    try:
        return subprocess.Popen(
            ["uvicorn", "app.api:app", "--host", "0.0.0.0", "--port", "8000"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
    except Exception as e:
        logger.error(f"Error starting API: {e}")
        sys.exit(1)

def start_ui():
    """Start the Streamlit UI."""
    logger.info("Starting Streamlit UI...")
    try:
        return subprocess.Popen(
            ["streamlit", "run", "app/ui.py", "--server.port", "8501", "--server.address", "0.0.0.0"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
    except Exception as e:
        logger.error(f"Error starting UI: {e}")
        sys.exit(1)

def main():
    """Run the application."""
    parser = argparse.ArgumentParser(description="Run the Grammar & Paraphrasing Tool")
    parser.add_argument("--api-only", action="store_true", help="Run only the API backend")
    parser.add_argument("--ui-only", action="store_true", help="Run only the UI frontend")
    args = parser.parse_args()
    
    api_process = None
    ui_process = None
    
    try:
        # Start components based on arguments
        if args.api_only:
            api_process = start_api()
            logger.info("API running at http://localhost:8000")
            
            # Keep the process running
            api_process.wait()
            
        elif args.ui_only:
            ui_process = start_ui()
            logger.info("UI running at http://localhost:8501")
            
            # Keep the process running
            ui_process.wait()
            
        else:
            # Start both components
            api_process = start_api()
            logger.info("API running at http://localhost:8000")
            
            # Wait for API to start
            time.sleep(2)
            
            ui_process = start_ui()
            logger.info("UI running at http://localhost:8501")
            
            # Keep both processes running
            while True:
                time.sleep(1)
                
    except KeyboardInterrupt:
        logger.info("Shutting down...")
        
    finally:
        # Clean up processes
        if api_process:
            api_process.terminate()
            logger.info("API stopped")
            
        if ui_process:
            ui_process.terminate()
            logger.info("UI stopped")

if __name__ == "__main__":
    main() 