"""Refresh the profile using only public, unauthenticated data."""
from html import escape
import json
from pathlib import Path
import re
from urllib.request import urlopen
import xml.etree.ElementTree as ET


def render(repos, feed):
    public = [repo for repo in repos if not repo["private"]]
    stars = sum(repo["stargazers_count"] for repo in public)
    posts = []
    for item in ET.fromstring(feed).findall("channel/item"):
        url = item.findtext("link", "")
        title = item.findtext("title", "").strip()
        if title and re.fullmatch(r"https://itsfinidi\.(?:github\.io|com)/en/blog/[\w-]+/", url):
            url = url.replace("https://itsfinidi.github.io/", "https://itsfinidi.com/")
            posts.append(f'- <a href="{url}">{escape(title)}</a>')
        if len(posts) == 3:
            break
    if not posts or not public:
        raise ValueError("Missing public data; keeping previous profile")
    return "\n".join(posts) + f"\n\n---\n\n**{len(public)}** public repositories · **{stars}** stars received"


if __name__ == "__main__":
    repos = []
    page = 1
    while True:
        with urlopen(f"https://api.github.com/users/itsfinidi/repos?type=owner&per_page=100&page={page}", timeout=20) as response:
            batch = json.load(response)
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1
    with urlopen("https://itsfinidi.github.io/en/blog/rss.xml", timeout=20) as response:
        block = render(repos, response.read())
    path = Path(__file__).with_name("README.md")
    before, rest = path.read_text().split("<!-- feed -->")
    _, after = rest.split("<!-- /feed -->")
    path.write_text(f"{before}<!-- feed -->\n{block}\n<!-- /feed -->{after}")
