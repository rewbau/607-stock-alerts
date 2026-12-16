
import urllib.request
from html.parser import HTMLParser

PRODUCT_PAGE = "https://www.pokemoncenter.com/category/tcg-cards"

class PageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.title = False
        self.title_text = ""
        self.text = []

    def handle_starttag(self, tag, attrs):
        if tag == "title":
            self.title = True

    def handle_endtag(self, tag):
        if tag == "title":
            self.title = False

    def handle_data(self, data):
        if self.title:
            self.title_text += data
        if data.strip():
            self.text.append(data.strip())

def main():
    request = urllib.request.Request(
        PRODUCT_PAGE,
        headers={"User-Agent": "Mozilla/5.0"}
    )

    with urllib.request.urlopen(request, timeout=30) as response:
        html = response.read().decode("utf-8", errors="replace")

    parser = PageParser()
    parser.feed(html)
    
    print("RESPONSE PREVIEW:")
    print(html[:1000])

    print("Page title:", parser.title_text)
    print("HTML length:", len(html))
    print("Product references:")

    for word in parser.text:
        if any(x in word.lower() for x in
               ["pokemon tcg", "sold out", "booster", "elite trainer"]):
            print("-", word)

if __name__ == "__main__":
    main()
