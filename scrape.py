import re
import time
import requests
import pandas as pd
from bs4 import BeautifulSoup
from urllib.parse import urljoin

HEADERS = {"User-Agent": "Mozilla/5.0"}
BASE = "https://www.lexaloffle.com"


def get_soup(url):
    r = requests.get(url, headers=HEADERS, timeout=20)
    r.raise_for_status()
    return BeautifulSoup(r.text, "html.parser")


def get_listing_links():
    links = []
    seen = set()
    page = 1

    while len(links) < 100:
        listing_url = f"{BASE}/bbs/?cat=7&carts_tab=1&page={page}#sub=2&mode=carts"
        soup = get_soup(listing_url)

        for a in soup.find_all("a", href=True):
            href = a["href"].strip()
            text = a.get_text(strip=True)

            if "tid=" in href and text and "Page" not in text and text != ">":
                full_url = urljoin(f"{BASE}/bbs/", href)

                if "/bbs/?tid=" in full_url and full_url not in seen:
                    seen.add(full_url)
                    links.append(full_url)

            if len(links) >= 100:
                break

        page += 1
        time.sleep(1)

    return links[:100]


def extract_title(soup):
    og = soup.find("meta", property="og:title")
    if og and og.get("content"):
        return og["content"].strip()

    title_tag = soup.find("title")
    if title_tag:
        title = title_tag.get_text(strip=True)
        if "::" in title:
            title = title.split("::")[0].strip()
        return title

    return ""


def extract_author(soup):
    page_text = soup.get_text("\n", strip=True)

    m = re.search(r"\bby\s+([A-Za-z0-9_]+)", page_text)
    if m:
        return m.group(1).strip()

    for a in soup.find_all("a", href=True):
        href = a["href"]
        txt = a.get_text(strip=True)
        if "uid=" in href and txt:
            return txt

    return ""


def extract_artwork(soup):
    og = soup.find("meta", property="og:image")
    if og and og.get("content"):
        return urljoin(BASE, og["content"])

    for img in soup.find_all("img"):
        src = img.get("src", "")
        if not src:
            continue

        src_lower = src.lower()
        if "preview" in src_lower or "cposts" in src_lower or "thumbs" in src_lower:
            return urljoin(BASE, src)

    return ""


def extract_game_code_and_license(soup):
    text = soup.get_text("\n", strip=True)

    game_code = ""
    license_text = ""

    m = re.search(r"Cart\s+#([^\s|]+)", text)
    if m:
        game_code = m.group(1).strip()

    licenses = [
        "No License",
        "CC4-BY-NC-SA",
        "CC4-BY-SA",
        "MIT",
        "GPL",
        "BSD"
    ]

    for lic in licenses:
        if lic in text:
            license_text = lic
            break

    return game_code, license_text


def extract_like_count(soup):
    text = soup.get_text("\n", strip=True)
    lines = [line.strip() for line in text.splitlines() if line.strip()]

    for i, line in enumerate(lines):
        if "Cart #" in line:
            for j in range(i + 1, min(i + 8, len(lines))):
                if re.fullmatch(r"\d+", lines[j]):
                    return lines[j]

    return ""


def extract_description(soup):
    text = soup.get_text("\n", strip=True)
    lines = [line.strip() for line in text.splitlines() if line.strip()]

    description_parts = []
    capture = False

    for line in lines:
        if line.startswith("Cart #"):
            capture = True
            continue

        if capture:
            if any(x in line for x in [
                "No License",
                "Code ▽",
                "Embed ▽",
                "Mark as Spam",
                "Mark as Abuse",
                "Please log in to post a comment",
                "Subscribe to this Thread",
                "Pin To Profile",
                "Copy and paste the snippet below"
            ]):
                continue

            if "•" in line and re.search(r"20\d{2}-\d{2}-\d{2}", line):
                break

            if len(line) > 3:
                description_parts.append(line)

        if len(" ".join(description_parts)) > 500:
            break

    return " ".join(description_parts[:8]).strip()


def extract_comments(soup, author):
    text = soup.get_text("\n", strip=True)
    lines = [line.strip() for line in text.splitlines() if line.strip()]

    comments = []
    current_comment = []
    collecting = False

    for line in lines:
        if "•" in line and re.search(r"20\d{2}-\d{2}-\d{2}", line):
            if current_comment:
                comment_text = " ".join(current_comment).strip()
                if comment_text:
                    comments.append(comment_text)
                current_comment = []

            collecting = True
            continue

        if collecting:
            if line in {"Mark as Spam", "Mark as Abuse"}:
                continue
            if line == author:
                continue
            if line.startswith("Cart #"):
                continue
            if len(line) > 2:
                current_comment.append(line)

        if len(comments) >= 5:
            break

    if current_comment and len(comments) < 5:
        comment_text = " ".join(current_comment).strip()
        if comment_text:
            comments.append(comment_text)

    return comments[:5]


def scrape_game(url):
    soup = get_soup(url)

    title = extract_title(soup)
    author = extract_author(soup)
    artwork = extract_artwork(soup)
    game_code, license_text = extract_game_code_and_license(soup)
    like_count = extract_like_count(soup)
    description = extract_description(soup)
    comments = extract_comments(soup, author)

    return {
        "name": title,
        "author": author,
        "artwork": artwork,
        "game_code": game_code,
        "license": license_text,
        "like_count": like_count,
        "description": description,
        "top_5_comments": " | ".join(comments),
        "url": url
    }


def main():
    links = get_listing_links()
    print("First 5 links:", links[:5])

    rows = []

    for i, link in enumerate(links, 1):
        try:
            print(f"[{i}/100] Scraping {link}")
            row = scrape_game(link)
            print(" ->", row["name"], "|", row["author"])
            rows.append(row)
            time.sleep(0.8)
        except Exception as e:
            print("Error:", link, e)

    df = pd.DataFrame(rows)
    df.to_csv("games.csv", index=False, encoding="utf-8")
    print("Saved games.csv with", len(df), "rows")


if __name__ == "__main__":
    main()