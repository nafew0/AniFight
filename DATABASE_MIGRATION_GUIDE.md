# Database Migration Guide: Mac to Production Server

Quick reference guide for exporting your AniFight database from Mac (PostgreSQL 16 + pgAdmin4) and importing it to your production server.

## Prerequisites

- PostgreSQL 16 installed on Mac
- pgAdmin4 installed on Mac
- SSH access to production server (questiz.com)
- Database `anifight_db` exists on both Mac and server

## Quick Steps Overview

1. **Export** database from Mac using pgAdmin4 or command line
2. **Transfer** SQL file to server via SCP
3. **Import** database on server
4. **Verify** data imported correctly

---

## Method 1: Using pgAdmin4 (Recommended for Beginners)

### Step 1: Export Database on Mac

1. Open **pgAdmin4**
2. In left sidebar: **Servers** → **PostgreSQL 16** → **Databases** → **anifight_db**
3. Right-click **anifight_db** → Select **Backup...**
4. In Backup dialog:

   **General Tab:**
   - Filename: `/Users/nafew/Desktop/anifight_backup.sql`
   - Format: **Plain**
   - Encoding: **UTF8**
   - Role name: (leave empty)

   **Data/Objects Tab:**
   - Sections: Check ✓ Pre-data, ✓ Data, ✓ Post-data
   - Type of objects: ✓ All
   - Do not save: Uncheck "Owner" and uncheck "Privilege"

5. Click **Backup** button
6. Wait for "Backup completed successfully" message
7. Close the dialog

The file `anifight_backup.sql` is now on your Desktop.

### Step 2: Transfer File to Server

Open **Terminal** on Mac:

```bash
# Upload backup file to server
scp /Users/nafew/Desktop/anifight_backup.sql root@questiz.com:/home/AniFight/

# Enter your server password when prompted
```

### Step 3: Import on Server

```bash
# SSH into your server
ssh root@questiz.com

# Navigate to project directory
cd /home/AniFight

# Import the database
sudo -u postgres psql anifight_db < anifight_backup.sql

# You'll see SQL statements being executed
# Wait for completion (no errors means success)
```

### Step 4: Verify Import

```bash
# Connect to database
sudo -u postgres psql anifight_db

# Check tables exist
\dt

# Check data counts
SELECT COUNT(*) FROM game_anime;
SELECT COUNT(*) FROM game_character;
SELECT COUNT(*) FROM game_gametemplate;

# List some anime names
SELECT id, name FROM game_anime LIMIT 5;

# Exit PostgreSQL
\q
```

### Step 5: Clean Up

```bash
# Remove backup file from server (optional)
rm /home/AniFight/anifight_backup.sql
```

---

## Method 2: Using Terminal (Command Line)

### Step 1: Export Database on Mac

```bash
# Open Terminal on Mac
cd /Users/nafew/Desktop

# Export database
pg_dump -U postgres -h localhost -d anifight_db -F p -f anifight_backup.sql

# Enter your PostgreSQL password when prompted

# Verify file was created
ls -lh anifight_backup.sql
```

### Step 2-5: Same as Method 1

Follow steps 2-5 from Method 1 above (Transfer → Import → Verify → Clean Up)

---

## Method 3: Data Only Export (Advanced)

Use this if you've already run migrations on the server and just need to import data.

### On Mac:

**Using pgAdmin4:**
1. Follow Method 1, but in **Data/Objects** tab, ONLY check "Data"
2. Save as `anifight_data_only.sql`

**Using Terminal:**
```bash
pg_dump -U postgres -h localhost -d anifight_db --data-only -f anifight_data_only.sql
```

### On Server:

```bash
# First ensure tables exist by running migrations
cd /home/AniFight/backend
source venv/bin/activate
python manage.py migrate
deactivate

# Then import data only
sudo -u postgres psql anifight_db < /home/AniFight/anifight_data_only.sql
```

---

## Troubleshooting

### Error: "role does not exist"

**Problem:** Backup file contains role/owner commands for a user that doesn't exist on server.

**Solution 1:** Edit the SQL file to remove owner statements:
```bash
# On server
nano anifight_backup.sql

# Remove or comment out lines like:
# ALTER TABLE public.game_anime OWNER TO nafew;
# (Add -- at the beginning to comment out)

# Save and try importing again
```

**Solution 2:** Create the user on server:
```bash
sudo -u postgres psql
CREATE ROLE nafew WITH LOGIN;
\q

# Then import
sudo -u postgres psql anifight_db < anifight_backup.sql
```

### Error: "relation already exists"

**Problem:** Tables already exist in the database.

**Solution:** Drop and recreate database:
```bash
sudo -u postgres psql

DROP DATABASE anifight_db;
CREATE DATABASE anifight_db;
CREATE USER anifight_user WITH PASSWORD 'your-password';
GRANT ALL PRIVILEGES ON DATABASE anifight_db TO anifight_user;
\q

# Now import
sudo -u postgres psql anifight_db < anifight_backup.sql
```

### Error: "permission denied"

**Problem:** File permissions or PostgreSQL user permissions.

**Solution:**
```bash
# Make sure file is readable
chmod 644 anifight_backup.sql

# Import as postgres user
sudo -u postgres psql anifight_db < anifight_backup.sql
```

### Encoding Issues

**Solution:** Import with explicit encoding:
```bash
sudo -u postgres psql -d anifight_db -f anifight_backup.sql -v ON_ERROR_STOP=1
```

---

## Verification Checklist

After importing, verify these:

```bash
# Connect to database
sudo -u postgres psql anifight_db

# 1. Check all tables exist
\dt
# Should see: game_anime, game_character, game_gametemplate, auth_user, etc.

# 2. Check anime count
SELECT COUNT(*) FROM game_anime;

# 3. Check character count
SELECT COUNT(*) FROM game_character;

# 4. Check game templates
SELECT id, name, is_published FROM game_gametemplate;

# 5. Check admin users exist
SELECT username, email, is_superuser FROM auth_user;

# 6. Sample data check
SELECT * FROM game_anime LIMIT 3;
SELECT name, anime_id FROM game_character LIMIT 5;

\q
```

---

## Important Notes

### Virtual Environment

- **DON'T** need venv for database operations (they use `sudo -u postgres`)
- **DO** need venv for Django migrations:
  ```bash
  source venv/bin/activate
  python manage.py migrate
  deactivate
  ```

### After Importing

Always run migrations after importing to ensure schema is current:
```bash
cd /home/AniFight/backend
source venv/bin/activate
python manage.py migrate
python manage.py collectstatic --noinput
deactivate
```

### Media Files

Database doesn't include uploaded images. If you have character/anime images:

```bash
# On Mac - compress media folder
cd "/Users/nafew/Documents/Web Projects copy/AniFight/backend"
tar -czf media.tar.gz media/

# Transfer to server
scp media.tar.gz root@questiz.com:/home/AniFight/backend/

# On server - extract
cd /home/AniFight/backend
tar -xzf media.tar.gz
rm media.tar.gz
```

---

## Quick Command Reference

```bash
# Export (Mac)
pg_dump -U postgres -h localhost -d anifight_db -F p -f anifight_backup.sql

# Transfer
scp anifight_backup.sql root@questiz.com:/home/AniFight/

# Import (Server)
sudo -u postgres psql anifight_db < anifight_backup.sql

# Verify (Server)
sudo -u postgres psql anifight_db -c "SELECT COUNT(*) FROM game_anime;"
sudo -u postgres psql anifight_db -c "SELECT COUNT(*) FROM game_character;"

# Run migrations (Server)
cd /home/AniFight/backend
source venv/bin/activate
python manage.py migrate
deactivate
```

---

## Need Help?

- Check PostgreSQL logs: `sudo journalctl -u postgresql -f`
- Check Django logs: `sudo journalctl -u anifight -f`
- Verify database connection in `/home/AniFight/backend/.env`
- See full deployment guide: [DEPLOYMENT.md](DEPLOYMENT.md)
