import os
import re


def main():
    title = os.environ.get("ISSUE_TITLE", "").strip().lower()
    raw_user = os.environ.get("ISSUE_USER", "visitor")
    user = re.sub(r"[^a-zA-Z0-9-]", "", raw_user) or "visitor"

    with open("README.md", "r", encoding="utf-8") as f:
        text = f.read()

    m = re.search(r"<!-- GUESTBOOK_START -->(.*?)<!-- GUESTBOOK_END -->", text, re.S)
    if not m:
        raise SystemExit("Guestbook markers not found in README.md")

    block = m.group(1)

    def bump(label):
        nonlocal block
        pat = rf"({re.escape(label)}:\s*)(\d+)"
        block = re.sub(pat, lambda g: f"{g.group(1)}{int(g.group(2)) + 1}", block, count=1)

    if "wave" in title:
        bump("Waves")
        action = "said hi"
    elif "fire" in title:
        bump("Likes")
        action = "liked the profile"
    elif "collab" in title:
        bump("Collabs")
        action = "pinged to collaborate"
    else:
        bump("Waves")
        action = "signed the guestbook"

    block = re.sub(
        r"Latest visitor:.*",
        f"Latest visitor: [@{user}](https://github.com/{user}) ({action})",
        block,
        count=1,
    )

    updated = text[: m.start(1)] + block + text[m.end(1) :]
    with open("README.md", "w", encoding="utf-8") as f:
        f.write(updated)


if __name__ == "__main__":
    main()
