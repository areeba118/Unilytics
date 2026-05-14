import pandas as pd

url = "https://en.wikipedia.org/wiki/List_of_unicorn_startup_companies"
tables = pd.read_html(url)

# Table 2 is the one with the actual unicorn data
df = tables[2].copy()
df.columns = df.columns.str.strip()

# Rename for convenience
df = df.rename(columns={
    'Valuation (US$ billions)': 'Valuation',
    'Valuation date': 'ValuationDate',
    'Country/ countries': 'Country',
    'Founder(s)': 'Founders'
})

# Drop rows with missing company names
df = df.dropna(subset=['Company'])

# Optional: filter only for India and US companies
filtered_df = df[df['Country'].str.contains("India|United States", case=False, na=False)]

# If needed, limit to 25 each
us_df = filtered_df[filtered_df['Country'].str.contains("United States", case=False)].head(25)
india_df = filtered_df[filtered_df['Country'].str.contains("India", case=False)].head(25)
final_df = pd.concat([us_df, india_df], ignore_index=True)

# Show the result
final_df.to_csv('unicorn_data.csv', index=False)
