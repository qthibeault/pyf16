from __future__ import annotations

import contextlib
import logging
import typing


class LoggerStream:
    def __init__(self, logger: logging.Logger, level: int):
        self.logger = logger
        self.level = level

    def write(self, buf: str) -> int:
        for line in buf.splitlines():
            if len(line) > 0:
                self.logger.log(self.level, line.rstrip())

        return len(buf)

    def flush(self) -> None:
        return


@contextlib.contextmanager
def streams_to_logger(
    logger: logging.Logger,
    *,
    stdout: bool = True,
    stderr: bool = True,
) -> typing.Generator[None, None, None]:
    with contextlib.ExitStack() as stack:
        if stdout:
            stack.enter_context(contextlib.redirect_stdout(LoggerStream(logger, logging.INFO)))

        if stderr:
            stack.enter_context(contextlib.redirect_stderr(LoggerStream(logger, logging.ERROR)))

        yield
