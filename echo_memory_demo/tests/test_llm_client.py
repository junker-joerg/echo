import os
import unittest

from echo.llm_client import is_openai_available


class TestLLMClient(unittest.TestCase):
    def test_openai_unavailable_without_key(self):
        old = os.environ.pop("OPENAI_API_KEY", None)
        try:
            self.assertFalse(is_openai_available())
        finally:
            if old is not None:
                os.environ["OPENAI_API_KEY"] = old


if __name__ == "__main__":
    unittest.main()
