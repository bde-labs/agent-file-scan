import os
import stat
from dataclasses import dataclass, field
from typing import Dict, List, Tuple

MAX_FILE_BYTES = 2 * 1024 * 1024
MAX_TOTAL_BYTES = 16 * 1024 * 1024


@dataclass
class Snapshot:
    files: Dict[str, bytes]
    symlinks: List[str]
    symlink_folders: List[str] = field(default_factory=list)
    special_files: List[str] = field(default_factory=list)
    oversized_files: List[str] = field(default_factory=list)


def select_scanned(paths: List[str]) -> List[Tuple[str, str]]:
    selected = []  # type: List[Tuple[str, str]]
    for path in paths:
        name = path.rsplit('/', 1)[-1]
        if path in ('.mcp.json', '.cursor/mcp.json'):
            selected.append((path, 'mcp'))
        elif (('/' not in path and name.lower() == 'readme.md') or
              name in ('AGENTS.md', 'CLAUDE.md') or path in ('.cursorrules', '.cursor/rules') or
              path.startswith('.cursor/rules/')):
            selected.append((path, 'text'))
    return sorted(selected)


def load_snapshot(root: str) -> Snapshot:
    files = {}  # type: Dict[str, bytes]
    symlinks = []  # type: List[str]
    symlink_folders = []  # type: List[str]
    special_files = []  # type: List[str]
    oversized_files = []  # type: List[str]
    total_bytes = 0

    def onerror(error: OSError) -> None:
        raise error

    for directory, folders, names in os.walk(root, followlinks=False, onerror=onerror):
        folders.sort()
        if '.git' in folders:
            folders.remove('.git')
        for folder in list(folders):
            full = os.path.join(directory, folder)
            path = os.path.relpath(full, root).replace(os.sep, '/')
            if os.path.islink(full):
                folders.remove(folder)
                if path in ('.cursor', '.cursor/rules'):
                    symlinks.append(path)
                    symlink_folders.append(path)
                elif select_scanned([path]):
                    symlinks.append(path)
        paths = [os.path.relpath(os.path.join(directory, name), root).replace(os.sep, '/') for name in names]
        for path, _ in select_scanned(paths):
            full = os.path.join(root, *path.split('/'))
            if os.path.islink(full):
                symlinks.append(path)
            elif not stat.S_ISREG(os.lstat(full).st_mode):
                special_files.append(path)
            else:
                flags = os.O_RDONLY | getattr(os, 'O_NONBLOCK', 0) | getattr(os, 'O_NOFOLLOW', 0)
                fd = os.open(full, flags)
                with os.fdopen(fd, 'rb') as source:
                    if not stat.S_ISREG(os.fstat(source.fileno()).st_mode):
                        special_files.append(path)
                    else:
                        limit = min(MAX_FILE_BYTES, MAX_TOTAL_BYTES - total_bytes)
                        size = os.fstat(source.fileno()).st_size
                        if size > limit:
                            oversized_files.append(path)
                            continue
                        data = source.read(limit)
                        total_bytes += len(data)
                        if len(data) != size or os.fstat(source.fileno()).st_size != size:
                            oversized_files.append(path)
                        else:
                            files[path] = data
    return Snapshot(files, symlinks, symlink_folders, special_files, oversized_files)
