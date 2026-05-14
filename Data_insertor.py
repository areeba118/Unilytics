import pandas as pd
from db import get_db_connection
import re

df = pd.read_csv('unicorn_data.csv')

# Set IDs (could be auto-incremented later)
country_map = {'India': 1, 'United States': 2}
industry_map = {
    'Aerospace': 1,
    'Artificial intelligence': 2,
    'Artificial Intelligence': 3,  # Consider merging with ID 2 if both mean the same
    'Financial services': 4,
    'Software': 5,
    'Video games': 6,
    'Defense technology': 7,
    'E-commerce': 8,
    'Consumer packaged goods': 9,
    'Financial technology': 10,
    'Collaborative software': 11,
    'Healthcare': 12,
    'Finance': 13,
    'Health': 14,
    'Workforce management': 15,
    'Blockchain, Web3': 16,
    'Hospitality': 17,
    'Fantasy sports': 18,
    'Computer security': 19,
    'Transportation': 20,
    'Health technology': 21,
    'Software as a service': 22,
    'Food delivery': 23,
    'B2B e-commerce': 24,
    'Electric vehicles': 25,
    'Social network': 26,
    'Insurance': 27,
    'Marketplace': 28,
    'Educational technology': 29
}

conn = get_db_connection()
cursor = conn.cursor()
founder_id_counter = 1
founder_map = {}  # To avoid duplicates like {"Elon Musk": 1}

conn = get_db_connection()
cursor = conn.cursor()

for i, row in df.iterrows():
    company = row['Company'].replace("'", "''")
    
    # Get company_id (assumes it's auto-incremented and already inserted)
    cursor.execute("SELECT company_id FROM companies WHERE company_name = ?", (company,))
    result = cursor.fetchone()
    if not result:
        continue
    company_id = result[0]

    founders_raw = row['Founders'] if 'Founders' in row else row.get('Founder(s)')
    if pd.isna(founders_raw):
        continue

    founders_list = [f.strip() for f in founders_raw.split(',')]

    for founder in founders_list:
        country_id = country_map.get(row['Country'])
        if founder not in founder_map:
            # Insert founder into founders table
            cursor.execute("""
                INSERT INTO founders (full_name, gender, country_id)
                VALUES (?, ?,?)
            """, (founder,"male",country_id))
            conn.commit()  # commit to get ID
            cursor.execute("select founder_id from founders where full_name=(?)", (founder))
            result=cursor.fetchone()
            founder_id=result[0]
            founder_map[founder] = founder_id
        else:
            founder_id = founder_map[founder]

        # Insert into companyfounders
        cursor.execute("""
            INSERT INTO companyfounders (company_id, founder_id)
            VALUES (?, ?)
        """, (company_id, founder_id))

conn.commit()
conn.close()



