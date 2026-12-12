
import truststore
truststore.inject_into_ssl()

import requests
from bs4 import BeautifulSoup

pages = [
    "/ug",
    "/programs",
    "/departments",
    "/m_e",
    "/mba",
]

for path in pages:
    url = "https://velammal.edu.in" + path

    print("\n" + "=" * 60)
    print("PAGE:", url)

    try:
        response = requests.get(url, timeout=20)
        print("Status:", response.status_code)

        soup = BeautifulSoup(response.text, "html.parser")

        print("Title:", soup.title.get_text(strip=True) if soup.title else "No title")
        print("Text:", soup.get_text(" ", strip=True)[:1500])

    except Exception as error:
        print("Error:", error)
