import contextlib
import io
import logging
import unittest

from asv_runner.console import Log


class TestConsoleMessageFormat(unittest.TestCase):
    def test_standard_logging_records_are_formatted(self):
        logger = logging.getLogger()
        original_handlers = logger.handlers[:]
        original_level = logger.level
        for handler in original_handlers:
            logger.removeHandler(handler)
        output = io.StringIO()
        try:
            log = Log()
            log.enable()
            with contextlib.redirect_stdout(output):
                logger.warning("processed %d items", 3)
                logger.info("result %(key)s", {"key": "ready"})
                logger.error(17)
                logger.info("first %s\nsecond %s", "line", "line")
                log.flush()
        finally:
            for handler in logger.handlers[:]:
                logger.removeHandler(handler)
                handler.close()
            for handler in original_handlers:
                logger.addHandler(handler)
            logger.setLevel(original_level)
        self.assertEqual(
            output.getvalue(),
            "· processed 3 items\n"
            "· result ready\n"
            "· 17\n"
            "· first line\n"
            "  second line\n\n",
        )


if __name__ == "__main__":
    unittest.main()
