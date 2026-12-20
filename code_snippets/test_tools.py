import json

from tools import (
    web_search,
    web_fetch,
    get_weather,
    get_current_time
)


def display(title, data):
    print(f"\n===== {title} =====")
    print(json.dumps(data, indent=4, ensure_ascii=False))


def main():
    print("\n===== CURRENT TIME =====")
    print(get_current_time())

    display(
        "WEATHER",
        get_weather("Delhi")
    )

    search_result = web_search(
        "latest artificial intelligence news",
        max_results=5
    )

    display("WEB SEARCH", search_result)
    print("\n===== WEB FETCH: SEARCH RESULT =====")

    if search_result.get("results"):
        url = search_result["results"][0]["url"]
        fetch_result = web_fetch(url)
        display("FETCH RESULT", fetch_result)
    else:
        print("No URLs available to fetch.")

    test_urls = [
        "https://example.com",
        "https://www.sciencedaily.com/news/computers_math/artificial_intelligence/"
    ]

    for url in test_urls:
        print(f"\n===== TESTING {url} =====")
        result = web_fetch(url)
        display("FETCH RESULT", result)


if __name__ == "__main__":
    main()
