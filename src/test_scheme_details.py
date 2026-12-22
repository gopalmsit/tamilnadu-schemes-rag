
import requests
from bs4 import BeautifulSoup

url = "https://www.tn.gov.in/scheme_details.php?id=MTU2Ng=="

response = requests.get(url, timeout=30)

soup = BeautifulSoup(response.text, "html.parser")

print("Status Code:", response.status_code)

print("\nSCHEME DETAILS")
print("=" * 60)

# Find all table rows
rows = soup.find_all("tr")

for row in rows:

    columns = row.find_all(["td", "th"])

    if len(columns) >= 2:

        field_name = columns[0].get_text(" ", strip=True)
        field_value = columns[1].get_text(" ", strip=True)

        if field_name or field_value:
            print(f"{field_name}: {field_value}")
