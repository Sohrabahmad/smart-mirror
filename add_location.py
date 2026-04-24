# add_location.py
from flask_auth_app import app, db
from sqlalchemy import text

def column_exists(table_name: str, column_name: str) -> bool:
    with db.engine.connect() as conn:
        result = conn.execute(text(f"PRAGMA table_info('{table_name}')"))
        cols = [row[1] for row in result]  # column name is at index 1
        return column_name in cols

with app.app_context():
    table = "user"
    col = "location"

    try:
        if column_exists(table, col):
            print(f"Column '{col}' already exists on table '{table}'. Nothing to do.")
        else:
            print(f"Adding column '{col}' to table '{table}'...")

            with db.engine.connect() as conn:
                conn.execute(text(f"ALTER TABLE {table} ADD COLUMN {col} VARCHAR(100) DEFAULT 'London';"))
                conn.commit()

            print(f"Column '{col}' added successfully!")

            # Verify
            with db.engine.connect() as conn:
                result = conn.execute(text(f"PRAGMA table_info('{table}')")).fetchall()
                print("Updated columns:")
                for row in result:
                    print(row)

    except Exception as e:
        print("Error:", e)
