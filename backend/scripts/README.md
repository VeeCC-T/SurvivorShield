# Database Seeding Scripts

This directory contains scripts for populating the SurvivorShield database with demo data.

## seed_resources.py

A standalone Python script that seeds the database with demo data. This script can be run directly or through the Django management command.

### What Gets Created

The seed script creates:

1. **Demo Users**
   - Admin account: `admin@example.com` / `admin123`
   - Regular user: `user@example.com` / `user123`

2. **Demo Resources** (20+ resources)
   - Shelters (3 locations)
   - Counseling Services (3 locations)
   - Legal Services (3 locations)
   - Hotlines (2 nationwide)
   - Medical Services (3 locations)
   - Support Groups (3 locations)
   - Housing Assistance (2 locations)
   - Financial Assistance (2 locations)
   - Employment Services (2 locations)

3. **Sample Reports**
   - 3 anonymous reports
   - 3 authenticated reports (from regular user)
   - 1 report marked as reviewed by admin

### Geographic Diversity

Resources are distributed across major US cities including:
- New York, NY
- Los Angeles, CA
- Chicago, IL
- Seattle, WA
- Austin, TX
- Boston, MA
- San Francisco, CA
- Washington, DC
- Miami, FL
- Denver, CO
- Portland, OR
- Atlanta, GA
- Philadelphia, PA
- Phoenix, AZ
- Minneapolis, MN
- San Diego, CA
- Detroit, MI
- Houston, TX
- Las Vegas, NV
- Nashville, TN
- Charlotte, NC

### Usage

#### Using Django Management Command (Recommended)

```bash
# Using Docker
make seed

# Or directly
docker-compose exec web python manage.py seed_data

# Without Docker
python manage.py seed_data
```

#### Using Standalone Script

```bash
# From backend directory
python scripts/seed_resources.py
```

#### Clear Existing Demo Data

To clear existing demo data before seeding:

```bash
python manage.py seed_data --clear
```

### Notes

- The script uses `get_or_create` to avoid duplicate entries
- If demo users already exist, they won't be recreated
- Resources are identified by name to prevent duplicates
- Reports are identified by title to prevent duplicates
- The script runs in a database transaction for data integrity

### Development

The actual seeding logic is implemented in the Django management command at:
`backend/authentication/management/commands/seed_data.py`

The standalone script is a thin wrapper that calls the management command.
