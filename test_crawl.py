import unittest
import crawl


class TestCrawl(unittest.TestCase):
    def test_normalize_url(self):
        URL = "https://blog.boot.dev/path"
        NORM_URL = "blog.boot.dev/path"

        self.assertEqual(NORM_URL, crawl.normalize_url(URL))

    def test_normalize_url_slash(self):
        URL = "https://blog.boot.dev/path/"
        NORM_URL = "blog.boot.dev/path"

        self.assertEqual(NORM_URL, crawl.normalize_url(URL))

    def test_normalize_caps(self):
        URL = "https://BLOG.boot.dev/PATH/"
        NORM_URL = "blog.boot.dev/path"

        self.assertEqual(NORM_URL, crawl.normalize_url(URL))

    def test_normalize_url_http(self):
        URL = "http://blog.boot.dev/path/"
        NORM_URL = "blog.boot.dev/path"

        self.assertEqual(NORM_URL, crawl.normalize_url(URL))

    def test_normalize_url_incorrect_format(self):
        URL = "https:///blog.boot.dev/path/"

        with self.assertRaises(ValueError):
            crawl.normalize_url(URL)

    def test_normalize_url_missing_dom(self):
        URL = "https:/blog.boot.dev/path/"

        with self.assertRaises(ValueError):
            crawl.normalize_url(URL)

    if __name__ == "__main__":
        unittest.main()
