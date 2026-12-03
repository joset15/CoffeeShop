"""PROBE, NEVER MERGED: deliberate defects to compare what each quality tool finds (issue #49).

Each defect has an id ([P1]...) to match the findings. This branch is deleted after the test.
"""

import hashlib
import os
import pickle
import subprocess

# [P1] Hard-coded credential.
DATABASE_PASSWORD = "Coffee-Shop-Admin-Password-42"


def probe_command_injection(user_input):
    """[P2] Command injection: user input in a shell command."""
    return subprocess.run("ls " + user_input, shell=True, check=False)


def probe_eval(expression):
    """[P3] eval of external data."""
    return eval(expression)


def probe_pickle(data):
    """[P4] Deserialization of untrusted data."""
    return pickle.loads(data)


def probe_weak_hash(text):
    """[P5] Weak hash for a password."""
    return hashlib.md5(text.encode()).hexdigest()


def probe_bare_except():
    """[P6] A bare except that hides every error."""
    try:
        return 1 / 0
    except:
        pass


def probe_mutable_default(item, items=[]):
    """[P7] Mutable default argument, shared between calls."""
    items.append(item)
    return items


def probe_path_traversal(name):
    """[P8] Path traversal: a file name from outside, opened without checks."""
    with open(os.path.join("/var/data", name), encoding="utf-8") as file:
        return file.read()


def probe_unused(value):
    """[P9] An unused variable, and a comparison with None using ==."""
    unused = value * 2
    return value == None
