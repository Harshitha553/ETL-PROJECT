# scripts/load_titanic.py

import os
import pandas as pd
from supabase import create_client, Client
from dotenv import load_dotenv

# 1. Initialize Supabase Client
def get_supabase_client() -> Client:
    load_dotenv()
    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_KEY")

    if not url or not key:
        raise ValueError("Missing SUPABASE_URL or SUPABASE_KEY in .env")

    return create_client(url, key)


# 2. Load CSV into Supabase (table must already exist)
def load_to_supabase(staged_path: str, table_name: str = "titanic_data") -> None:
    # Make staged_path absolute if needed
    if not os.path.isabs(staged_path):
        staged_path = os.path.abspath(
            os.path.join(os.path.dirname(__file__), staged_path)
        )

    print(f"Looking for the data file at: {staged_path}")

    if not os.path.exists(staged_path):
        print(f"Error: File not found at {staged_path}")
        print("Run transform_titanic.py first to generate the transformed CSV.")
        return

    try:
        supabase = get_supabase_client()
        df = pd.read_csv(staged_path)

        total_rows = len(df)
        batch_size = 50

        print(f"Loading {total_rows} rows into '{table_name}'")

        # Insert in batches
        for i in range(0, total_rows, batch_size):
            batch = df.iloc[i : i + batch_size].copy()

            # Replace NaNs with None so Supabase/Postgres accepts them
            batch = batch.where(pd.notnull(batch), None)

            records = batch.to_dict("records")

            try:
                response = supabase.table(table_name).insert(records).execute()
                end = min(i + batch_size, total_rows)
                print(f"Inserted rows {i + 1}–{end} of {total_rows}")
            except Exception as e:
                print(f"Error in batch {i // batch_size + 1}: {str(e)}")
                continue

        print(f"Finished loading Titanic data into '{table_name}'")

    except Exception as e:
        print(f"Error loading data: {e}")


if __name__ == "__main__":
    # Build path to data/staged/titanic_transformed.csv
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    staged_csv_path = os.path.join(base_dir, "data", "staged", "titanic_transformed.csv")

    # IMPORTANT: create the table 'titanic_data' manually in Supabase before running this
    load_to_supabase(staged_csv_path, table_name="titanic_data")
