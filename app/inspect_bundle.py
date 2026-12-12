
import truststore
truststore.inject_into_ssl()

import requests
import re

url = "https://velammal.edu.in/static/js/main.39d0f79c.js"

response = requests.get(url, timeout=30)
response.raise_for_status()
js = response.text

keywords = [
    "admission",
    "department",
    "course",
    "academics",
    "static/pdfs",
    ".pdf",
    "about",
    "contact",
    "api",
]

for keyword in keywords:
    print(f"\n--- {keyword.upper()} ---")

    matches = list(re.finditer(re.escape(keyword), js, re.IGNORECASE))

    for match in matches[:8]:
        start = max(0, match.start() - 150)
        end = min(len(js), match.end() + 250)
        print(js[start:end])
