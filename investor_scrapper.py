# investor_scraper.py

import requests
from bs4 import BeautifulSoup
import pandas as pd

# Sample site with public unicorn data - this is a placeholder
url = "https://www.cbinsights.com/research-unicorn-companies"  # If changed, update selector logic accordingly

response = requests.get(url)
soup = BeautifulSoup(response.text, 'html.parser')

companies = []
investors = []

# Simulated parsing logic
# Replace with actual selectors based on page structure
rows = soup.select('table tr')  # Example selector
for row in rows:
    cols = row.find_all('td')
    if len(cols) >= 2:
        company = cols[0].get_text(strip=True)
        investor_list = cols[1].get_text(strip=True).split(',')  # Assuming investor names are comma-separated
        for investor in investor_list:
            companies.append(company)
            investors.append(investor.strip())

df = pd.DataFrame({
    'Company': companies,
    'Investor': investors
})

df.to_csv('investors.csv', index=False)
print(f"[INFO] Saved {len(df)} investor-company pairs to investors.csv")
