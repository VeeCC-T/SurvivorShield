#!/usr/bin/env python
"""
Seed script for SurvivorShield database.

This script can be run directly or through Django management command.
It creates demo data including users, resources, and reports.

Usage:
    python scripts/seed_resources.py
    
Or use the Django management command:
    python manage.py seed_data
"""
import os
import sys
import django

# Setup Django environment
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'survivorshield.settings')
django.setup()

from django.core.management import call_command


def main():
    """Run the seed_data management command."""
    print("SurvivorShield Database Seeding")
    print("=" * 50)
    
    try:
        call_command('seed_data')
    except Exception as e:
        print(f"\nError: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
