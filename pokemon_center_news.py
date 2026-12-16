
import json
import os
import urllib.request
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin

SOURCE = (
    "https://press.pokemon.com/en/"
    "Search/Results?SearchText=pokemon+tcg"
)

STATE_FILE = Path("pokemon_press_seen.json")
WEBHOOK = os.environ["DISCORD_WEBHOOK_URL"]


class LinkParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.current_href = None
        self.current_text = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.current_href = dict(attrs).get("href")
            self.current_text = []

    def handle_data(self, data):
        if self.current_href is not None:
            self.current_text.append(data)

    def handle_endtag(self, tag):
        if tag == "a" and self.current_href is not None:
            title = " ".join("".join(self.current_text).split())
            if "pokemon tcg" in title.lower():
                self.links.append({
                    "title": title,
                    "url": urljoin(SOURCE, self.current_href)
                })
            self.current_href = None
            self.current_text = []


def fetch_products():
    request = urllib.request.Request(
        SOURCE,
        headers={"User-Agent": "607-Stock-Alerts/1.0"}
    )

    with urllib.request.urlopen(request, timeout=20) as response:
        html = response.read().decode("utf-8", errors="replace")

    parser = LinkParser()
    parser.feed(html)

    products = {
        item["url"]: item
        for item in parser.links
        if item["url"].startswith("https://press.pokemon.com/")
    }

    if not products:
        raise RuntimeError(
            "No TCG listings found. The official page may have changed."
        )

    return products


def send_alert(item):
    message = {
        "username": "607 Stock Alerts",
        "embeds": [{
            "title": "📰 New Official Pokémon TCG Listing",
            "description": item["title"],
            "url": item["url"],
            "color": 16711935,
            "footer": {
                "text": "607 Pokémon Community | Official Pokémon news"
            }
        }]
    }

    data = json.dumps(message).encode("utf-8")
    request = urllib.request.Request(
        WEBHOOK,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    with urllib.request.urlopen(request, timeout=20) as response:
        if response.status not in (200, 204):
            raise RuntimeError("Discord notification failed")


def main():
    products = fetch_products()
    current = set(products)

    if not STATE_FILE.exists():
        STATE_FILE.write_text(
            json.dumps(sorted(current), indent=2),
            encoding="utf-8"
        )
        print(f"Initial setup: recorded {len(current)} listings.")
        return

    previous = set(json.loads(
        STATE_FILE.read_text(encoding="utf-8")
    ))

    new_items = current - previous

    for url in sorted(new_items):
        send_alert(products[url])
        print(f"Alert sent: {products[url]['title']}")

    STATE_FILE.write_text(
        json.dumps(sorted(current), indent=2),
        encoding="utf-8"
    )

    print(f"Checked {len(current)} listings.")
    print(f"New listings: {len(new_items)}")


if __name__ == "__main__":
    main()
