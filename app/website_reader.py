
import requests
import truststore
truststore.inject_into_ssl()
import certifi
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from collections import deque
from pathlib import Path


START_URL = "https://velammal.edu.in/"
MAX_PAGES = 15

def collect_website_data():

    visited = set()
    queue = deque([START_URL])
    all_content = []

    domain = urlparse(START_URL).netloc

    headers = {
        "User-Agent": "VEC-VoiceConnect-AI/1.0"
    }

    while queue and len(visited) < MAX_PAGES:

        url = queue.popleft()

        if url in visited:
            continue

        visited.add(url)

        try:
            response = requests.get(
                           url,
                           headers=headers,
                           timeout=15
                       )
            response.raise_for_status()

            if "text/html" not in response.headers.get(
                "Content-Type", ""
            ):
                continue

            soup = BeautifulSoup(response.text, "html.parser")

            for tag in soup([
                "script", "style", "noscript",
                "header", "footer"
            ]):
                tag.decompose()

            title = soup.title.get_text(strip=True) if soup.title else url
            content = soup.get_text(separator=" ", strip=True)

            if content:
                all_content.append(
                    f"\n\nPAGE: {title}\nURL: {url}\n{content}"
                )

            for link in soup.find_all("a", href=True):

                next_url = urljoin(url, link["href"])
                parsed = urlparse(next_url)

                if (
                    parsed.netloc == domain
                    and parsed.scheme in ["http", "https"]
                    and next_url not in visited
                    and not parsed.path.lower().endswith(
                        (".jpg", ".png", ".jpeg", ".zip")
                    )
                ):
                    clean_url = next_url.split("#")[0]
                    if clean_url not in visited:
                        queue.append(clean_url)

            print("Read:", url)

        except requests.RequestException as error:
            print("Could not read:", url, error)

    output = Path("data")
    output.mkdir(exist_ok=True)

    file_path = output / "vec_website.txt"
    file_path.write_text(
        "\n".join(all_content),
        encoding="utf-8"
    )

    print("\nWebsite reading completed!")
    print("Pages visited:", len(visited))
    print("Saved to:", file_path.resolve())


if __name__ == "__main__":
    collect_website_data()
