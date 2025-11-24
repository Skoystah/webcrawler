import unittest
import crawl


class Testcrawl(unittest.TestCase):
    def test_crawl_h1(self):
        HTML = """
        <html>
          <body>
            <h1>Welcome to Boot.dev</h1>
            <main>
              <p>Learn to code by building real projects.</p>
              <p>This is the second paragraph.</p>
            </main>
          </body>
        </html>
        """
        exp_h1 = "Welcome to Boot.dev"

        self.assertEqual(exp_h1, crawl.get_h1_from_html(HTML))

    def test_crawl_h1_missing(self):
        HTML = """
        <html>
          <body>
            <main>
              <p>Learn to code by building real projects.</p>
              <p>This is the second paragraph.</p>
            </main>
          </body>
        </html>
        """

        self.assertEqual("", crawl.get_h1_from_html(HTML))

    def test_crawl_p(self):
        HTML = """
        <html>
          <body>
            <h1>Welcome to Boot.dev</h1>
            <main>
              <p>Learn to code by building real projects.</p>
              <p>This is the second paragraph.</p>
            </main>
          </body>
        </html>
        """
        exp_p = "Learn to code by building real projects."

        self.assertEqual(exp_p, crawl.get_first_paragraph_from_html(HTML))

    def test_crawl_p_main_prio(self):
        HTML = """
        <html>
          <body>
            <h1>Welcome to Boot.dev</h1>
            <p>Some outside paragraph</p>
            <main>
              <p>Learn to code by building real projects.</p>
              <p>This is the second paragraph.</p>
            </main>
          </body>
        </html>
        """
        exp_p = "Learn to code by building real projects."

        self.assertEqual(exp_p, crawl.get_first_paragraph_from_html(HTML))

    def test_crawl_p_missing(self):
        HTML = """
        <html>
          <body>
            <h1>Welcome to Boot.dev</h1>
            <main>
              Learn to code by building real projects.
            </main>
          </body>
        </html>
        """

        self.assertEqual("", crawl.get_first_paragraph_from_html(HTML))

    def test_get_urls(self):
        BASE_URL = "https://boot.dev"
        HTML = """
        <html>
          <body>
            <a href="https://blog.boot.dev">Go to Boot.dev</a>
            <img src="/logo.png" alt="Boot.dev Logo" />
          </body>
        </html>
        """

        exp_url = ["https://blog.boot.dev"]

        self.assertEqual(exp_url, crawl.get_urls_from_html(HTML, BASE_URL))

    def test_get_urls_href_missing(self):
        BASE_URL = "https://boot.dev"
        HTML = """
        <html>
          <body>
            <a>Go to Boot.dev</a>
            <img src="/logo.png" alt="Boot.dev Logo" />
          </body>
        </html>
        """

        exp_url = []

        self.assertEqual(exp_url, crawl.get_urls_from_html(HTML, BASE_URL))

    def test_get_urls_from_relative(self):
        BASE_URL = "https://boot.dev"
        HTML = """
        <html>
          <body>
            <a href="subscribe">Subscribe to Boot.dev</a>
          </body>
        </html>
        """

        exp_url = ["https://boot.dev/subscribe"]

        self.assertEqual(exp_url, crawl.get_urls_from_html(HTML, BASE_URL))

    def test_get_multiple_urls(self):
        BASE_URL = "https://boot.dev"
        HTML = """
        <html>
          <body>
            <a href="https://blog.boot.dev">Go to Boot.dev</a>
            <img src="/logo.png" alt="Boot.dev Logo" />
            <a href="https://boot.dev">Go to main</a>
          </body>
        </html>
        """

        exp_url = ["https://blog.boot.dev", "https://boot.dev"]

        self.assertEqual(exp_url, crawl.get_urls_from_html(HTML, BASE_URL))

    def test_get_images(self):
        BASE_URL = "https://blog.boot.dev"
        HTML = """
            <html>
              <body>
                <a href="https://blog.boot.dev">Go to Boot.dev</a>
                <img src="/logo.png" alt="Boot.dev Logo" />
              </body>
            </html>
            """

        exp_url = ["https://blog.boot.dev/logo.png"]

        self.assertEqual(exp_url, crawl.get_images_from_html(HTML, BASE_URL))

    def test_extract_page_data_basic(self):
        input_url = "https://blog.boot.dev"
        input_body = """<html><body>
            <h1>Test Title</h1>
            <p>This is the first paragraph.</p>
            <a href="/link1">Link 1</a>
            <img src="/image1.jpg" alt="Image 1">
        </body></html>"""
        actual = crawl.extract_page_data(input_body, input_url)
        expected = {
            "url": "https://blog.boot.dev",
            "h1": "Test Title",
            "first_paragraph": "This is the first paragraph.",
            "outgoing_links": ["https://blog.boot.dev/link1"],
            "image_urls": ["https://blog.boot.dev/image1.jpg"],
        }
        self.assertEqual(actual, expected)


if __name__ == "__main__":
    unittest.main()
