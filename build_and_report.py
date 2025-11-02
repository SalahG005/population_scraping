from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
import pandas as pd
import time
import os

# ---------- Step 1: Scrape Wikipedia table ----------
chrome_options = Options()
chrome_options.add_argument("--headless")
chrome_options.add_argument("--no-sandbox")
chrome_options.add_argument("--disable-dev-shm-usage")

chromedriver_path = os.path.join(os.getcwd(), "drivers", "chromedriver.exe")
service = Service(chromedriver_path)
driver = webdriver.Chrome(service=service, options=chrome_options)

url = "https://en.wikipedia.org/wiki/List_of_states_and_union_territories_of_India_by_population"
driver.get(url)
time.sleep(3)

table = driver.find_element(By.CLASS_NAME, "wikitable")

headers = [
    "Rank",
    "State or Union Territory",
    "Population (2011 Census)",
    "%",
    "India Growth (2001–2012)",
    "2023 Population estimate",
    "Rural pop.",
    "Urban pop.",
    "Density (per km2)",
    "Sex ratio (per 1000 female)"
]

rows = table.find_elements(By.TAG_NAME, "tr")
data = []
for row in rows[1:]:
    cols = row.find_elements(By.TAG_NAME, "td")
    if len(cols) > 0:
        cols_text = [c.text.strip().replace(',', '') for c in cols[:10]]
        data.append(cols_text)

wiki_df = pd.DataFrame(data, columns=headers)

numeric_cols = [
    "Population (2011 Census)",
    "2023 Population estimate",
    "Rural pop.",
    "Urban pop.",
    "Density (per km2)",
    "Sex ratio (per 1000 female)"
]

for col in numeric_cols:
    if col in wiki_df.columns:
        wiki_df[col] = pd.to_numeric(wiki_df[col].str.replace(r'[^\d.]','', regex=True), errors='coerce')

driver.quit()
print("Wikipedia scrape complete!")

# ---------- Step 2: Load order.xlsx ----------
orders_df = pd.read_excel("orders.xlsx")

# Standardize state column for merging
orders_df['ship-state'] = orders_df['ship-state'].str.upper()
wiki_df['State or Union Territory'] = wiki_df['State or Union Territory'].str.upper()

# ---------- Step 3: Merge population data into orders ----------
merged_df = orders_df.merge(
    wiki_df,
    how='left',
    left_on='ship-state',
    right_on='State or Union Territory'
)

# Optional: Drop duplicate state column
# merged_df.drop(columns=['State or Union Territory'], inplace=True)

# ---------- Step 4: Save final merged dataset ----------
merged_df.to_excel("orders_with_population.xlsx", index=False)
print("Merged dataset saved as 'orders_with_population.xlsx'.")
