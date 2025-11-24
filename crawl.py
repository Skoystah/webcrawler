import asyncio
import aiohttp
import http
import urllib.parse
from bs4 import BeautifulSoup


class AsyncCrawler:
    def __init__(
        self,
        base_url: str,
        max_concurrency: int,
        max_pages: int,
    ):
        self.base_url = base_url
        self.base_domain = urllib.parse.urlparse(base_url).netloc
        self.page_data = {}
        self.lock = asyncio.Lock()
        self.max_concurrency = max_concurrency
        self.max_pages = max_pages
        self.semaphore = asyncio.Semaphore(value=max_concurrency)
        self.session = aiohttp.ClientSession()
        self.should_stop = False
        self.all_tasks = set()

    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.session.close()

    async def add_page_visit(self, normalized_url):
        async with self.lock:
            if self.should_stop:
                return False

            if len(self.page_data) >= self.max_pages:
                self.should_stop = True
                print("Reached max pages to crawl")
                for task in self.all_tasks:
                    if not task.done():
                        task.cancel()
                return False

            if normalized_url in self.page_data:
                return False
            self.page_data[normalized_url] = None
            return True

    async def get_html(self, url):
        async with self.session.get(
            url, headers={"User-Agent": "BootCrawler/1.0"}
        ) as res:
            if not res:
                raise Exception("Error fetching response")

            if res.status >= http.HTTPStatus.BAD_REQUEST:
                raise Exception("Error in request")

            content_header = res.headers.get("Content-Type")
            if not content_header or not content_header.startswith("text/html"):
                raise TypeError("Content type is not text/html")

            return await res.text()

    async def crawl_page(
        self,
        current_url: str | None = None,
    ):
        # print(
        #     f"Crawling page {current_url} with {len(self.page_data)} visited of {self.max_pages}"
        # )
        if self.should_stop:
            return

        if current_url is None:
            current_url = self.base_url

        parsed_url = urllib.parse.urlparse(current_url)
        parsed_base_url = urllib.parse.urlparse(self.base_url)

        if parsed_url.netloc != parsed_base_url.netloc:
            return

        norm_url = normalize_url(current_url)
        if not await self.add_page_visit(norm_url):
            return

        async with self.semaphore:
            try:
                html = await self.get_html(current_url)
            except TypeError:
                return
            except Exception as e:
                raise Exception(e)

            if html is None:
                return

            data = extract_page_data(html, current_url)

            if data is None:
                return

            self.page_data[norm_url] = data

        tasks = []
        for url in data["outgoing_links"]:
            task = asyncio.create_task(self.crawl_page(url))
            tasks.append(task)
            self.all_tasks.add(task)

        try:
            await asyncio.gather(*tasks, return_exceptions=True)
        # except asyncio.exceptions.CancelledError:
        #     pass
        finally:
            for task in tasks:
                self.all_tasks.discard(task)
        return

    async def crawl(self, base_url: str) -> dict[str, dict[str, str]]:
        await self.crawl_page(base_url)
        return self.page_data


def normalize_url(url: str) -> str:
    parsed_url = urllib.parse.urlparse(url)

    if not parsed_url.netloc:
        raise ValueError("Url not formatted correctly")

    if parsed_url.netloc.startswith("/"):
        raise ValueError("Url not formatted correctly")

    base_url = f"{parsed_url.netloc}{parsed_url.path.removesuffix('/')}"
    return base_url.lower()


def get_h1_from_html(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")

    return soup.h1.get_text() if soup.h1 else ""


def get_first_paragraph_from_html(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")

    if soup.main is None or soup.main.p is None:
        p = soup.p
    else:
        p = soup.main.p

    return p.get_text() if p else ""


def get_urls_from_html(html, base_url: str) -> list[str]:
    soup = BeautifulSoup(html, "html.parser")

    urls = []

    for link in soup.find_all("a"):
        href = link.get("href")
        if href is None:
            continue
        url = urllib.parse.urljoin(base_url, str(href))
        urls.append(url)

    return urls


def get_images_from_html(html, base_url: str) -> list[str]:
    soup = BeautifulSoup(html, "html.parser")

    images = []

    for image in soup.find_all("img"):
        src = image.get("src")
        if src is None:
            continue

        url = urllib.parse.urljoin(base_url, str(src))
        images.append(url)

    return images


def extract_page_data(html, page_url: str) -> dict[str, str]:
    page_data = {}

    page_data["url"] = page_url
    page_data["h1"] = get_h1_from_html(html)
    page_data["first_paragraph"] = get_first_paragraph_from_html(html)
    page_data["outgoing_links"] = get_urls_from_html(html, page_url)
    page_data["image_urls"] = get_images_from_html(html, page_url)

    return page_data


async def crawl_site_async(
    base_url: str, max_concurrency: int, max_pages: int
) -> dict[str, dict[str, str]]:
    crawler = AsyncCrawler(base_url, max_concurrency, max_pages)
    async with crawler:
        return await crawler.crawl(base_url)
