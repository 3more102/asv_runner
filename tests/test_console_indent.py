import contextlib
import io
import logging
import unittest

from asv_runner.console import Log


class TestConsoleIndent(unittest.TestCase):
    def test_indent_is_restored_after_nested_exception(self):
        log = Log()
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            log._stream_formatter(
                logging.LogRecord("log", logging.INFO, "", 0, "outer", (), None)
            )
            with log.indent():
                log._stream_formatter(
                    logging.LogRecord("log", logging.INFO, "", 0, "inner", (), None)
                )
                try:
                    with log.indent():
                        log._stream_formatter(
                            logging.LogRecord(
                                "log", logging.INFO, "", 0, "nested", (), None
                            )
                        )
                        raise RuntimeError("benchmark failed")
                except RuntimeError:
                    pass
                log._stream_formatter(
                    logging.LogRecord("log", logging.INFO, "", 0, "recovered", (), None)
                )
            log._stream_formatter(
                logging.LogRecord("log", logging.INFO, "", 0, "done", (), None)
            )
            log.flush()
        self.assertEqual(
            output.getvalue(),
            "· outer\n·· inner\n··· nested\n·· recovered\n· done\n",
        )


if __name__ == "__main__":
    unittest.main()
