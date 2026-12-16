
import urllib.request
from html.parser import HTMLParser

TARGET_URL = "https://www.target.com/s?searchTerm=pokemon%20trading%20cards"

class PageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.title = False
        self.title_text = ""

    def handle_starttag(self, tag, attrs):
        if tag == "title":
            self.title = True

    def handle_endtag(self, tag):
        if tag == "title":
            self.title = False

    def handle_data(self, data):
        if self.title:
            self.title_text += data

def main():
    request = urllib.request.Request(
        TARGET_URL,
        headers={"User-Agent": "Mozilla/5.0"}
    )

    with urllib.request.urlopen(request, timeout=30) as response:
        html = response.read().decode("utf-8", errors="replace")
        print("HTTP status:", response.status)
        print("Final URL:", response.url)
        print("Content type:", response.headers.get("Content-Type"))

    parser = PageParser()
    parser.feed(html)

    print("Page title:", parser.title_text)
    print("HTML length:", len(html))
    print("Response preview:")
    print(html[:1000])

if __name__ == "__main__":
    main()
