"""Explicit, single-writer checkpoint storage in a caller-owned private directory."""
import os
from pathlib import Path
from stat import S_IMODE
from recovery_checkpoint import Checkpoint, MAX_SEED_BYTES, restore_checkpoint, _digest

def _private_directory(directory: Path) -> Path:
    if directory.is_symlink() or not directory.is_dir():
        raise ValueError("checkpoint directory must be an existing real directory")
    if os.name != "posix":
        raise ValueError("private filesystem permissions require platform-specific verification")
    if S_IMODE(directory.stat().st_mode) & 0o077:
        raise ValueError("checkpoint directory must be private to its owner")
    return directory

def save_checkpoint(directory: Path, checkpoint: Checkpoint) -> Path:
    """Create a new file, never overwrite. Caller provides independently trusted anchor."""
    root = _private_directory(directory)
    # Verify the provided content and digest match even if caller created the object.
    import hashlib
    if (not isinstance(checkpoint.payload, bytes) or len(checkpoint.payload) > MAX_SEED_BYTES
        or hashlib.sha256(checkpoint.payload).hexdigest() != _digest(checkpoint.sha256)):
        raise ValueError("invalid checkpoint")
    target = root / (checkpoint.sha256 + ".json")
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
    fd = os.open(target, flags, 0o600)
    with os.fdopen(fd, "wb") as stream:
        stream.write(checkpoint.payload)
        stream.flush()
        os.fsync(stream.fileno())
    # The directory entry must survive a crash, too.
    directory_fd = os.open(root, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
    try:
        os.fsync(directory_fd)
    finally:
        os.close(directory_fd)
    return target

def load_checkpoint(directory: Path, *, expected_sha256: str,
                    expected_instance_id: str, expected_canon_sha256: str):
    root = _private_directory(directory)
    target = root / (_digest(expected_sha256) + ".json")
    if target.is_symlink():
        raise ValueError("checkpoint may not be a symlink")
    fd = os.open(target, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
    with os.fdopen(fd, "rb") as stream:
        if S_IMODE(os.fstat(stream.fileno()).st_mode) & 0o077:
            raise ValueError("checkpoint file is not private")
        payload = stream.read(MAX_SEED_BYTES + 1)
    return restore_checkpoint(payload, expected_sha256=expected_sha256,
                              expected_instance_id=expected_instance_id,
                              expected_canon_sha256=expected_canon_sha256)
