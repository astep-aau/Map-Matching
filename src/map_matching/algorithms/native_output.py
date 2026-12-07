"""Silence the native FMM (C++/spdlog) output for the duration of a call.

FMM writes its diagnostics with spdlog, which goes straight to the process file
descriptors and bypasses Python entirely - an spdlog `[warning]` for every
unmatched trajectory makes the `[match]` progress lines unreadable. The Python
bindings (checked against the installed `fmm.py`) expose no log level setter,
so the only reliable way is to point the process stdout/stderr file descriptors
at /dev/null while matching.

Measured on the installed build: spdlog writes to file descriptor 1 (stdout);
stderr is redirected as well, because native code is free to write there.

Standalone by design: only the standard library is imported, so the helper can
be used and tested without the database or the rest of the project.
"""

import ctypes
import os
import sys
from contextlib import contextmanager


def _flush_all() -> None:
    """Flush Python's streams and the C library's buffers.

    Flushing before the swap of file descriptors and again before restoring
    them keeps spdlog's buffered lines inside the block, and keeps Python's
    buffered stdout out of /dev/null.
    """
    sys.stdout.flush()
    sys.stderr.flush()
    ctypes.CDLL(None).fflush(None)


@contextmanager
def silence_native_output():
    """Send file descriptors 1 (stdout) and 2 (stderr) to /dev/null.

    Python's own `print`/`typer.echo` are swallowed as well while the block is
    active, so keep progress output outside it. The descriptors are always
    restored, including when the block raises.
    """
    _flush_all()

    devnull = os.open(os.devnull, os.O_WRONLY)
    try:
        saved_stdout = os.dup(1)
        saved_stderr = os.dup(2)
    except OSError:
        os.close(devnull)
        raise

    try:
        os.dup2(devnull, 1)
        os.dup2(devnull, 2)
        yield
    finally:
        # Whatever spdlog buffered so far is flushed to /dev/null, not to the
        # restored descriptors.
        _flush_all()
        os.dup2(saved_stdout, 1)
        os.dup2(saved_stderr, 2)
        os.close(saved_stdout)
        os.close(saved_stderr)
        os.close(devnull)
