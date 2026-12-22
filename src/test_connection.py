
import requests
from bs4 import BeautifulSoup

url = "https://www.tn.gov.in/scheme_list.php?dep_id=Mg=="

response = requests.get(url, timeout=30)

print("Status Code:", response.status_code)

soup = BeautifulSoup(response.text, "html.parser")

print("Page Title:", soup.title.get_text(strip=True) if soup.title else "No title")

print("\nWebsite Content Preview:\n")

print(soup.get_text(separator="\n", strip=True)[:2000])
