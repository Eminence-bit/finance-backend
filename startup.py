#!/usr/bin/env python
"""
Startup script to initialize and test the application.
"""
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    print("Attempting to import and initialize application...")
    
    # Test imports
    from app.core.database import init_db
    from app.models.models import User, FinancialRecord
    from app.core.config import settings
    
    print(f"[1/4] Settings loaded: {settings.app_name}")
    print(f"[2/4] Models imported: User, FinancialRecord")
    
    # Initialize database
    init_db()
    print(f"[3/4] Database initialized at {settings.database_url}")
    
    # Test loading main app
    from main import app
    print(f"[4/4] FastAPI app loaded successfully")
    
    print("\nAll systems ready!")
    print(f"Start server with: uvicorn main:app --reload")
    
except Exception as e:
    print(f"Error during initialization: {type(e).__name__}")
    print(f"Message: {str(e)}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
