import sys
import crawl
import asyncio
from timeit import default_timer as timer
import csv_report


async def main_async():
    MAX_CONCURRENCY = 10
    MAX_PAGES = 25

    _, *args = sys.argv

    if len(args) == 0:
        print("no website provided")
        sys.exit(1)

    max_concurrency = int(args[1]) if len(args) > 1 else MAX_CONCURRENCY
    max_pages = int(args[2]) if len(args) > 2 else MAX_PAGES

    BASE_URL = args[0]

    # print(f"starting crawl of {BASE_URL}")
    start = timer()
    page_data = await crawl.crawl_site_async(BASE_URL, max_concurrency, max_pages)
    end = timer()
    # for key in page_data.keys():
    #     if page_data[key] is None:
    #         continue
    #     print(f"Url: {key} has {len(page_data[key]['outgoing_links'])} outgoing links.")
    # print(f"Crawled a total of {len(page_data.keys())} keys")
    #
    # for page in page_data.values():
    #     if page is None:
    #         continue
    #     # `page` is the dict with "url", "h1", "first_paragraph", etc.
    #     print(page["url"], page["h1"])
    #
    # print(f"Finished in {end - start}s")

    csv_report.write_csv_report(page_data)


if __name__ == "__main__":
    asyncio.run(main_async())
