"""Coordinate readers and publishers of on-disk retrieval indexes."""

import os
from collections.abc import Iterator
from contextlib import contextmanager
from fcntl import LOCK_EX, LOCK_SH, flock
from pathlib import Path


@contextmanager
def index_lock(index_dir: Path, *, exclusive: bool = False) -> Iterator[None]:
    """Keep a reader's snapshot in place until it has loaded the index."""
    descriptor = os.open(index_dir, os.O_RDONLY | os.O_DIRECTORY)
    try:
        flock(descriptor, LOCK_EX if exclusive else LOCK_SH)
        yield
    finally:
        os.close(descriptor)
