
import truststore
truststore.inject_into_ssl()

import requests
from bs4 import BeautifulSoup

url = "https://velammal.edu.in/"

response = requests.get(url, timeout=20)

print("Status:", response.status_code)
print("HTML size:", len(response.text))

soup = BeautifulSoup(response.text, "html.parser")

print("\nPAGE TITLE:")
print(soup.title.get_text(strip=True) if soup.title else "No title")

print("\nLINKS FOUND:")

for link in soup.find_all("a", href=True):
    print(link.get_text(" ", strip=True), "->", link["href"])

print("\nSCRIPTS FOUND:")

for script in soup.find_all("script", src=True):
    print(script["src"])
