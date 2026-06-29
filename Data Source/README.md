# FoxPro Sandbox

A tiny, deliberately messy legacy database so you can practice the one
move at the heart of your whole project: getting old data into PostgreSQL
correctly.

## What's in the box

| File | What it is |
|------|-----------|
| `PATIENTS.DBF` | A fake FoxPro table. Looks like a real department's records. |
| `PATIENTS.FPT` | The companion file holding the long "notes" text. Must stay next to the DBF. |
| `migrate.py` | The script that reads the old file and loads it into PostgreSQL. |

## The traps baked into this data (on purpose)

1. **Accented names** stored in an old DOS code page. Read it wrong and they corrupt or crash.
2. **Two deleted records** that are still physically in the file. FoxPro hides them; you have to decide if they come over.
3. **Empty dates** that are not really dates.
4. **A multi line memo** field, the kind that breaks naive imports.

These are the exact things that bite real migrations. Beat them here first.

## Setup (one time)

### 1. Install PostgreSQL on your laptop
- Mac: `brew install postgresql@16` then `brew services start postgresql@16`
- Ubuntu: `sudo apt install postgresql`
- Windows: download the installer from postgresql.org

### 2. Create the practice database
```
createdb legacy_lab
```
If it asks for a user/password, note them and update the top of `migrate.py`.

### 3. Install the two Python libraries
```
pip install dbfread psycopg2-binary
```

## Run it
```
python3 migrate.py
```

You should see it rebuild a staging table, load 8 rows, and print a profile.
Check that the names still read José, André, and Müller. If they look like
garbage, the code page is wrong, which is the whole lesson.

## Things to try (this is how you actually learn)

1. Change `CODEPAGE` at the top of `migrate.py` to `"utf-8"` and run it. Watch it break. Change it back.
2. Open `psql legacy_lab` and run `SELECT * FROM staging_patients;` to poke the data by hand.
3. Decide: should the two deleted records be migrated? There is no single right answer. That is the kind of question you take to the department.
4. Run `migrate.py` twice in a row. Notice it does not duplicate or break. That "safe to rerun" quality is what makes a migration trustworthy.

## Why staging instead of straight into real tables

You load the data ugly and untouched first, look at it, and only then
shape it into clean, typed tables. Staging is your inspection bench. Skipping
it is how people import 600,000 rows and discover the problems afterward.
