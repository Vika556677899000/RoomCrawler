import os
import sys


def is_frozen() -> bool:
    return getattr(sys, "frozen", False)


def project_root() -> str:
    if is_frozen():
        return getattr(sys, "_MEIPASS", os.path.dirname(sys.executable))
    return os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


def resource_path(*parts: str) -> str:
    return os.path.join(project_root(), *parts)


def writable_path(*parts: str) -> str:
    if is_frozen():
        base = os.path.dirname(sys.executable)
    else:
        base = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    return os.path.join(base, *parts)
