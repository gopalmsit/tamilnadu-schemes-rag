
import requests
from bs4 import BeautifulSoup

url = "https://www.tn.gov.in/scheme_list.php?dep_id=Mg=="

response = requests.get(url, timeout=30)

soup = BeautifulSoup(response.text, "html.parser")

# Find all links
links = soup.find_all("a")

print("Total links found:", len(links))

print("\nSCHEME LINKS")
print("=" * 60)

count = 0

for link in links:

    href = link.get("href", "")
    scheme_name = link.get_text(strip=True)

    if "scheme_details.php" in href:

        count += 1

        if href.startswith("http"):
            scheme_url = href
        else:
            scheme_url = requests.compat.urljoin(url, href)

        print(f"\n{count}. Scheme Name: {scheme_name}")
        print("   URL:", scheme_url)

print("\nTotal scheme links extracted:", count)
