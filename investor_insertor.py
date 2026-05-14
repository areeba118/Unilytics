# investor_insertor.py

import pandas as pd
from db import get_db_connection

df = pd.read_csv('investors.csv')

conn = get_db_connection()
cursor = conn.cursor()

investor_map = {}
investor_id_counter = 1

for i, row in df.iterrows():
    company = row['Company'].replace("'", "''")
    investor = row['Investor'].strip()

    # Get company ID
    cursor.execute("SELECT company_id FROM companies WHERE company_name = ?", (company,))
    result = cursor.fetchone()
    if not result:
        continue  # Skip unknown companies

    company_id = result[0]

    # Add investor if not already added
    if investor not in investor_map:
        cursor.execute("""
            INSERT INTO investors (full_name)
            VALUES (?)
        """, (investor,))
        conn.commit()
        cursor.execute("SELECT investor_id FROM investors WHERE full_name = ?", (investor,))
        investor_id = cursor.fetchone()[0]
        investor_map[investor] = investor_id
    else:
        investor_id = investor_map[investor]

    # Link investor to company
    cursor.execute("""
        INSERT INTO companyinvestors (company_id, investor_id)
        VALUES (?, ?)
    """, (company_id, investor_id))

conn.commit()
conn.close()
print("[INFO] Investor data inserted and linked successfully.")
