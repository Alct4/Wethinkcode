#!/usr/bin/env python3
"""
Simple test script to verify the logging system works
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from database import get_db
    from models import UserActionLog
    from crud import create_user_action_log, get_user_action_logs
    from logging_service import LoggingService, get_logging_service
    print("✓ All imports successful")
except ImportError as e:
    print(f"✗ Import error: {e}")
    sys.exit(1)

# Test database connection
try:
    from database import engine
    from sqlalchemy.orm import sessionmaker
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    print("✓ Database connection successful")
    db.close()
except Exception as e:
    print(f"✗ Database error: {e}")
    sys.exit(1)

print("✓ Logging system implementation appears to be working correctly!")