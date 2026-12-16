
import json
import os
import urllib.request
import urllib.error

PRODUCT_PAGE = "https://www.pokemoncenter.com/category/tcg-cards"

def main():
    request = urllib.request.Request(
        PRODUCT_PAGE,
        headers={
            "User-Agent": "607-Stock-Alerts/1.0"
        }
    )

    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            print("HTTP status:", response.status)
            print("Content type:", response.headers.get("Content-Type"))
            print("Page access test completed.")
            print("No inventory data has been collected.")
    except urllib.error.HTTPError as error:
        print("Website returned HTTP status:", error.code)
        raise
    except Exception as error:
        print("Connection test failed:", str(error))
        raise

if __name__ == "__main__":
    main()
