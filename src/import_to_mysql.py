import pandas as pd
import pymysql
from pathlib import Path
import os
from dotenv import load_dotenv

load_dotenv()

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
# CSV_FILE = BASE_DIR / "data" / "processed" / "clean_delivered_orders.csv"
# CSV_FILE = BASE_DIR / "data" / "processed" / "clean_refunds.csv"
# CSV_FILE = BASE_DIR / "data" / "raw" / "experiment_assignment.csv"
# CSV_FILE = BASE_DIR / "data" / "raw" / "stores.csv"
CSV_FILE = BASE_DIR / "data" / "raw" / "cost_rider_by_hour.csv"

# MySQL connection
connection = pymysql.connect(
    host="localhost",
    port=3306,
    user="root",
    password=os.getenv("MYSQL_PASSWORD"),
    database="zippto_night_owl",
    charset="utf8mb4",
    autocommit=False
)

try:
    df = pd.read_csv(CSV_FILE)

    # Convert missing values to SQL NULL
    df = df.astype(object).where(pd.notna(df), None)

    columns = list(df.columns)
    column_sql = ", ".join(f"`{col}`" for col in columns)
    placeholders = ", ".join(["%s"] * len(columns))

    create_sql = f"""
    CREATE TABLE cost_rider_by_hour (
        {", ".join(f"`{col}` TEXT" for col in columns)}
    )
    """

    with connection.cursor() as cursor:
        cursor.execute("DROP TABLE IF EXISTS cost_rider_by_hour")
        cursor.execute(create_sql)

        insert_sql = f"""
        INSERT INTO cost_rider_by_hour ({column_sql})
        VALUES ({placeholders})
        """

        batch_size = 5000

        for start in range(0, len(df), batch_size):
            batch = df.iloc[start:start + batch_size]
            cursor.executemany(
                insert_sql,
                batch.values.tolist()
            )
            connection.commit()
            print(f"Imported {min(start + batch_size, len(df)):,} / {len(df):,} rows")

    print("Import completed successfully.")

except Exception:
    connection.rollback()
    raise

finally:
    connection.close()