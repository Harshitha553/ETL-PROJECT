import os
import pandas as pd
from supabase import create_client, Client
from dotenv import load_dotenv

# Initialize Supabase Client
def get_supabase_client() -> Client:
    load_dotenv()
    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_KEY")
    if not url or not key:
        raise ValueError("Missing Supabase URL or Supabase KEY in .env")
    return create_client(url, key)

def load_to_supabase(staged_path: str, table_name: str = "iris_data"):

    # 1. Make staged_path absolute if it's a relative path
    if not os.path.isabs(staged_path):
        base_dir = os.path.dirname(__file__)   # <-- fixed: __file__
        staged_path = os.path.abspath(os.path.join(base_dir, staged_path))

    # 2. Inform where we’re looking for the file
    print(f"Looking for the data file at: {staged_path}")

    # 3. Check if the file exists
    if not os.path.exists(staged_path):
        print(f"Error: file not found at: {staged_path}")
        print("Run transform_iris.py first to generate iris_transformed.csv")
        return

    try:
        # 4. Connect to Supabase
        supabase = get_supabase_client()

        # 5. Read the CSV into a DataFrame
        df = pd.read_csv(staged_path)

        # 6. Setup batch insertion
        total_rows = len(df)
        batch_size = 50
        print(f"Loading {total_rows} rows into '{table_name}'")

        # 7. Insert in batches
        for i in range(0, total_rows, batch_size):
            # Take a slice of 50 rows (or less for last batch)
            batch = df.iloc[i:i + batch_size].copy()

            # Replace NaN with None (for Supabase/Postgres)
            batch = batch.where(pd.notnull(batch), None)

            # Convert DataFrame to list of dicts
            records = batch.to_dict("records")

            try:
                # Insert into Supabase table
                response = supabase.table(table_name).insert(records).execute()
                end = min(i + batch_size, total_rows)
                print(f"Inserted rows {i + 1} – {end} of {total_rows}")
            except Exception as e:
                print(f"Error in batch {i // batch_size + 1}: {str(e)}")
                continue

        print(f"Finished loading Iris dataset into '{table_name}'")

    except Exception as e:
        print(f"Error loading data: {e}")

if __name__ == "__main__":   # <-- fixed: __name__, "__main__"
    staged_csv_path = os.path.join("..", "data", "staged", "iris_transformed.csv")
    load_to_supabase(staged_csv_path)
