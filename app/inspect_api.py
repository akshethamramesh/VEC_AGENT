
import truststore
truststore.inject_into_ssl()

import requests
import re

url = "https://velammal.edu.in/static/js/main.39d0f79c.js"

response = requests.get(url, timeout=30)
response.raise_for_status()
js = response.text

keywords = [
    "landing_page_data",
    "main-backend",
    "baseURL",
    "axios.create",
    "departments",
    "programs",
]

for keyword in keywords:
    print(f"\n{'=' * 20} {keyword} {'=' * 20}")

    positions = [m.start() for m in re.finditer(
        re.escape(keyword), js, re.IGNORECASE
    )]

    for pos in positions[:5]:
        start = max(0, pos - 400)
        end = min(len(js), pos + 700)
        print(js[start:end])
        print("\n---")
