import json
import os
import re
import urllib.request
from html.parser import HTMLParser

TARGET_URL = "https://www.target.com/s?searchTerm=pokemon%20trading%20cards"
HISTORY_FILE = "target_stock_history.json"

class ProductParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.products = {}
        self.in_title = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)

        if tag == "title":
            self.in_title = True

        if tag == "a":
            href = attrs.get("href", "")
            if "/p/" in href:
                match = re.search(r"/p/([^/?]+)", href)
                if match:
                    self.products[match.group(1)] = {
                        "id": match.group(1),
                        "url": "https://www.target.com" + href.split("?")[0]
                    }

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False

    def handle_data(self, data):
        pass


def main():
    request = urllib.request .Request(
        TARGET_URL,
        headers={"User-Agent": "Mozilla/5.0"}
    )

    with urllib.request.urlopen(request, timeout=30) as response:
        html = response.read().decode("utf-8", errors="replace")
        print("Target HTTP status:", response.status)

    parser = ProductParser()
    parser.feed(html)

    products = list(parser.products.values())

    if not products:
        print("No product links found.")
        print("Target may be serving a dynamic or restricted page.")
        return

    print("Products found:", len(products))

    old_products = {}
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r") as file:
            old_products = json.load(file)

    new_products = {
        product["id"]: product
        for product in products
    }

    for product_id, product in new_products.items():
        if product_id not in old_products:
            print("NEW PRODUCT:", product["url"])

    with open(HISTORY_FILE, "w") as file:
        json.dump(new_products, file, indent=2)

    print("Product scan completed.")


if __name__ == "__main__":
    main()
