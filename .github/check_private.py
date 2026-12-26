#!/usr/bin/env python3
"""Fail if any file in the history of the given revisions holds photo/video metadata or an email address.

Usage: check_private.py REV...  |  check_private.py --self-test
Strip a photo with: exiftool -all= photo.jpg   (then amend the commit, history is scanned too)
"""
import re
import subprocess
import sys

# Any EXIF/XMP is rejected, not just GPS: it also carries timestamps and device details.
METADATA = [b"Exif\0\0", b"eXIf", b"EXIF", b"Raw profile type exif", b"http://ns.adobe.com/xap/",
            b"<x:xmpmeta", b"\xa9xyz", b"com.apple.quicktime.location"]
TIFF = (b"II*\0", b"MM\0*")  # TIFF, DNG and most camera raw formats
EMAIL = re.compile(rb"[A-Za-z0-9._%+-]+@(?:[A-Za-z0-9-]+\.)+[A-Za-z]{2,}")
# Add an address here if you mean to publish it.
ALLOWED_EMAIL = re.compile(rb"^git@|noreply|@example\.(?:com|org)$")


def problem(data):
    if b"\0" in data:  # binary
        if data.startswith(TIFF) or any(m in data for m in METADATA):
            return "photo/video metadata (may include location)"
    elif any(not ALLOWED_EMAIL.search(m) for m in EMAIL.findall(data)):
        return "email address"


def git(*args, stdin=None):
    return subprocess.run(["git", *args], input=stdin, stdout=subprocess.PIPE, check=True).stdout


def main(revs):
    bad = 0
    for line in git("rev-list", "--objects", *revs, "--").splitlines():
        sha, _, path = line.partition(b" ")
        if not path or git("cat-file", "-t", sha.decode()).strip() != b"blob":
            continue
        why = problem(git("cat-file", "blob", sha.decode()))
        if why:
            bad += 1  # CI logs are public: name the file, never print the match
            print(f"BLOCKED {path.decode(errors='replace')} ({sha.decode()[:10]}): {why}")
    return 1 if bad else 0


def self_test():
    assert problem(b"\xff\xd8\xff\xe1\0\x10Exif\0\0MM")
    assert problem(b"\x89PNG\r\n\0\0\0\x08eXIf")
    assert problem(b"II*\0rest")
    assert problem(b"\0\0\0\x18ftypqt  \xa9xyz")
    assert problem(b"mail someone" + b"@" + b"gmail.com")
    assert not problem(b"\xff\xd8\xff\xe0\0\x10JFIF\0")
    assert not problem(b"git@github.com:a/b, x@example.com, self.Wx @ x")
    print("self-test ok")


if __name__ == "__main__":
    args = sys.argv[1:]
    if args == ["--self-test"]:
        self_test()
    elif args:
        sys.exit(main(args))
    else:
        sys.exit(__doc__)
