import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from fixture.server import Handler


class FixtureTests(unittest.TestCase):
    def test_api(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        base = f"http://127.0.0.1:{server.server_port}"
        try:
            with urlopen(base + "/api/items") as response:
                self.assertEqual(json.load(response)["items"][0], "alpha")
            with urlopen(Request(base + "/api/echo", data=b'{"message":"test"}')) as response:
                self.assertEqual(json.load(response)["message"], "test")
            with self.assertRaises(HTTPError) as error:
                urlopen(Request(base + "/api/echo", data=b'{}'))
            self.assertEqual(error.exception.code, 400)
        finally:
            server.shutdown()
            server.server_close()
            thread.join()


if __name__ == "__main__":
    unittest.main()
