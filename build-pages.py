"""
Makes a file for each page of the site from index.html, so every page has its own address
(0dos.online/kairos, 0dos.online/products ...) with its own title and link preview.

index.html is the only file to edit. GitHub runs this script by itself after every push that
changes index.html (.github/workflows/build-pages.yml) and commits the files it writes:
products.html, kairos.html, ..., 404.html and sitemap.xml. GitHub Pages serves kairos.html
at 0dos.online/kairos.

To preview other pages on your computer before pushing, run:  python build-pages.py
"""
import html
import pathlib
import re

SITE = "https://0dos.online"
ROOT = pathlib.Path(__file__).parent

# page: (title, description, show in Google)
PAGES = {
    "products": ("All Products | ODOS",
                 "Shop every ODOS piece: oversized tees, hoodies, sweatpants, caps, mugs, tech accessories and bags. "
                 "Free shipping across Egypt, cash on delivery available.", True),
    "kairos": ("KAIROS: The GRIT Collection | ODOS",
               "KAIROS is the ODOS limited-drop line. The GRIT collection: the tee, the sweatpants and the cap, out now. "
               "Free shipping across Egypt.", True),
    "story": ("The Path & The Moment | ODOS",
              "What ODOS and KAIROS mean. ODOS is Greek for path, KAIROS for the moment. Every choice is a path.", True),
    "contact": ("Contact | ODOS",
                "Got a question about an order, a product or a bulk order? Message ODOS directly or use the contact form.", True),
    "faq": ("FAQ | ODOS",
            "Answers about ODOS orders, shipping across Egypt, cash on delivery, printing and exchanges.", True),
    "policies": ("Policies | ODOS",
                 "ODOS privacy, cookies, terms, refunds and exchanges.", True),
    "track": ("Track Your Order | ODOS", "Track your ODOS order.", False),
    "cart": ("Your Cart | ODOS", "Your ODOS cart.", False),
    "wishlist": ("Your Wishlist | ODOS", "The ODOS pieces you saved.", False),
}


def swap(doc, pattern, new, label):
    out, n = re.subn(pattern, new, doc, count=1)
    if n != 1:
        raise SystemExit("build-pages: could not find the " + label + " in index.html")
    return out


def page_doc(src, title, desc, url, index):
    t, d = html.escape(title, quote=True), html.escape(desc, quote=True)
    doc = swap(src, r"<title>.*?</title>", "<title>" + t + "</title>", "<title>")
    doc = swap(doc, r'<meta name="description" content="[^"]*">', '<meta name="description" content="' + d + '">', "description")
    doc = swap(doc, r'<link rel="canonical" href="[^"]*">', '<link rel="canonical" href="' + url + '">', "canonical link")
    doc = swap(doc, r'<meta property="og:url" content="[^"]*">', '<meta property="og:url" content="' + url + '">', "og:url")
    doc = swap(doc, r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="' + t + '">', "og:title")
    doc = swap(doc, r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="' + d + '">', "og:description")
    doc = swap(doc, r'<meta name="twitter:title" content="[^"]*">', '<meta name="twitter:title" content="' + t + '">', "twitter:title")
    doc = swap(doc, r'<meta name="twitter:description" content="[^"]*">', '<meta name="twitter:description" content="' + d + '">', "twitter:description")
    if not index:
        doc = swap(doc, r"(<title>)", '<meta name="robots" content="noindex">\n\\1', "<title>")
    return doc


def main():
    src = (ROOT / "index.html").read_text(encoding="utf-8")
    written = []
    for name, (title, desc, index) in PAGES.items():
        (ROOT / (name + ".html")).write_text(page_doc(src, title, desc, SITE + "/" + name, index), encoding="utf-8", newline="")
        written.append(name + ".html")

    # any other address shows the home page, kept out of Google
    title = re.search(r"<title>(.*?)</title>", src).group(1)
    desc = re.search(r'<meta name="description" content="([^"]*)">', src).group(1)
    (ROOT / "404.html").write_text(page_doc(src, html.unescape(title), html.unescape(desc), SITE + "/", False), encoding="utf-8", newline="")
    written.append("404.html")

    urls = [SITE + "/"] + [SITE + "/" + n for n, (_, _, index) in PAGES.items() if index]
    sitemap = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
               + "".join("  <url><loc>" + u + "</loc></url>\n" for u in urls) + "</urlset>\n")
    (ROOT / "sitemap.xml").write_text(sitemap, encoding="utf-8", newline="")
    written.append("sitemap.xml")
    print("build-pages: wrote " + ", ".join(written))


if __name__ == "__main__":
    main()
