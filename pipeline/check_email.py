"""Check a built digest email before it is sent.

The daily task writes the finished email to two files (HTML and plain text) and runs this
script before calling the Gmail send tool. It exits 0 and prints OK only if both files hold a
real digest. On 27-29 Nov 2026 the task sent emails whose whole body was "placeholder";
this check exists so that can never reach the readers again.

Usage: python3 -m pipeline.check_email email.html email.txt
"""
import sys

MIN_CHARS = 2000
BANNED = ("placeholder", "{{", "todo")


def problems(text, label):
    """Return a list of reasons this email part is not a real digest (empty list = fine)."""
    found = []
    if len(text) <= MIN_CHARS:
        found.append(f"{label}: only {len(text)} characters (needs over {MIN_CHARS})")
    if "Sources" not in text:
        found.append(f'{label}: no "Sources" section')
    if "[1]" not in text:
        found.append(f"{label}: no [1] reference")
    lower = text.lower()
    for word in BANNED:
        if word in lower:
            found.append(f'{label}: contains "{word}"')
    return found


def main(argv):
    if len(argv) != 3:
        print("usage: python3 -m pipeline.check_email email.html email.txt")
        return 2
    found = []
    for path, label in ((argv[1], "htmlBody"), (argv[2], "body")):
        try:
            with open(path, encoding="utf-8") as f:
                text = f.read()
        except OSError as e:
            found.append(f"{label}: cannot read {path} ({e.strerror})")
            continue
        found += problems(text, label)
    if found:
        print("NOT OK - do not send:")
        for p in found:
            print(" -", p)
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
