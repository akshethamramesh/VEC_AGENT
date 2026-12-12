
import asyncio
from pathlib import Path
from playwright.async_api import async_playwright

PAGES = [
    "https://velammal.edu.in/",
    "https://velammal.edu.in/ug",
    "https://velammal.edu.in/programs",
    "https://velammal.edu.in/departments",
    "https://velammal.edu.in/m_e",
    "https://velammal.edu.in/mba",
    "https://velammal.edu.in/phd",
]

async def read_website():

    all_content = []

    async with async_playwright() as p:

        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()

        for url in PAGES:

            try:
                print("\nReading:", url)

                await page.goto(
                    url,
                    wait_until="networkidle",
                    timeout=60000
                )

                await page.wait_for_timeout(3000)

                title = await page.title()

                content = await page.locator("body").inner_text()

                all_content.append(
                    f"\n\nPAGE: {title}\nURL: {url}\n{content}"
                )

                print("Extracted:", len(content), "characters")

            except Exception as error:
                print("Error:", error)

        await browser.close()

    output = Path("data")
    output.mkdir(exist_ok=True)

    file_path = output / "vec_website.txt"

    file_path.write_text(
        "\n".join(all_content),
        encoding="utf-8"
    )

    print("\nWebsite extraction completed!")
    print("Saved:", file_path.resolve())

asyncio.run(read_website())
