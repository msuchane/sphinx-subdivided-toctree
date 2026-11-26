"""Check the positive Ulwazi dirhtml fixture in desktop and narrow Chromium layouts.

Usage: python tests/check_ulwazi_browser.py /path/to/positive-ulwazi-dirhtml-enabled
Requires Playwright and an existing Chromium executable (CHROMIUM overrides the path).
"""

import argparse
import functools
import http.server
import os
import re
import threading
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

EXPANDED_CAPTIONS = [
    "Root caption",
    "Alpha",
    "Omega",
    "Hidden caption",
    "Child caption",
]


def caption(nav, text):
    return nav.locator("span.caption-text").filter(
        has_text=re.compile(f"^{re.escape(text)}$")
    )


def branch(nav, title):
    link = nav.locator("a.reference.internal").filter(
        has_text=re.compile(f"^{re.escape(title)}$")
    )
    return link.first.locator("xpath=ancestor::li[1]")


def branch_control(item):
    return item.locator(":scope > .nav-item > label")


def branch_checkbox(item):
    return item.locator(":scope > .nav-item > input.toctree-checkbox")


def check_caption_layout(nav, captions):
    drawer = nav.locator(".p-side-navigation__drawer")
    assert drawer.evaluate("element => element.scrollWidth <= element.clientWidth + 1")
    drawer_box = drawer.bounding_box()
    assert drawer_box is not None
    for text in captions:
        item = caption(nav, text)
        expect(item).to_be_visible()
        assert item.evaluate("element => getComputedStyle(element).whiteSpace") != "nowrap"
        box = item.bounding_box()
        assert box is not None and box["height"] > 0
        assert box["x"] >= drawer_box["x"] - 1
        assert box["x"] + box["width"] <= drawer_box["x"] + drawer_box["width"] + 1


def check_desktop(base_url, screenshot_dir):
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            executable_path=os.environ.get("CHROMIUM", "/snap/bin/chromium"),
            headless=True,
            args=["--no-sandbox"],
        )
        try:
            page = browser.new_page(viewport={"width": 1280, "height": 900})
            page.goto(f"{base_url}/unrelated/")
            nav = page.locator("nav#drawer")
            expect(caption(nav, "Root caption")).to_be_visible()
            expect(caption(nav, "Alpha")).to_be_hidden()
            expect(caption(nav, "Child caption")).to_be_hidden()
            expect(caption(nav, "Sibling caption")).to_be_hidden()
            expect(branch(nav, "One")).to_be_hidden()
            expect(branch(nav, "Deep")).to_be_hidden()
            expect(branch(nav, "Sibling leaf")).to_be_hidden()

            guide = branch(nav, "Guide")
            guide_checkbox = branch_checkbox(guide)
            expect(guide_checkbox).not_to_be_checked()
            branch_control(guide).click()
            expect(guide_checkbox).to_be_checked()
            expect(caption(nav, "Alpha")).to_be_visible()
            expect(caption(nav, "Omega")).to_be_visible()
            expect(caption(nav, "Hidden caption")).to_be_visible()
            expect(branch(nav, "One")).to_be_visible()

            child = branch(nav, "Child")
            branch_control(child).click()
            expect(branch_checkbox(child)).to_be_checked()
            expect(caption(nav, "Child caption")).to_be_visible()
            expect(branch(nav, "Deep")).to_be_visible()
            expect(caption(nav, "Alpha")).to_be_visible()
            check_caption_layout(nav, EXPANDED_CAPTIONS)
            if screenshot_dir:
                page.screenshot(path=str(screenshot_dir / "desktop.png"), full_page=True)

            page.goto(f"{base_url}/guide/child/deep/")
            nav = page.locator("nav#drawer")
            expect(branch_checkbox(branch(nav, "Guide"))).to_be_checked()
            expect(branch_checkbox(branch(nav, "Child"))).to_be_checked()
            expect(caption(nav, "Alpha")).to_be_visible()
            expect(caption(nav, "Child caption")).to_be_visible()
            current = nav.locator("a[aria-current='page']")
            expect(current).to_have_text("Deep")

            sibling = branch(nav, "Sibling")
            expect(branch_checkbox(sibling)).not_to_be_checked()
            branch_control(sibling).click()
            expect(caption(nav, "Sibling caption")).to_be_visible()
            expect(branch(nav, "Sibling leaf")).to_be_visible()
            expect(caption(nav, "Alpha")).to_be_visible()
            expect(caption(nav, "Child caption")).to_be_visible()
            check_caption_layout(
                nav,
                [
                    "Root caption",
                    "Alpha",
                    "Omega",
                    "Hidden caption",
                    "Child caption",
                    "Sibling caption",
                ],
            )
        finally:
            browser.close()


def check_narrow(base_url, screenshot_dir):
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            executable_path=os.environ.get("CHROMIUM", "/snap/bin/chromium"),
            headless=True,
            args=["--no-sandbox"],
        )
        try:
            page = browser.new_page(viewport={"width": 390, "height": 844})
            page.goto(f"{base_url}/unrelated/")
            nav = page.locator("nav#drawer")
            opener = page.locator("button.has-icon.js-drawer-toggle").first
            expect(opener).to_be_visible()
            expect(opener).to_have_attribute("aria-expanded", "false")
            opener.click()
            expect(nav).to_have_class(re.compile("is-drawer-expanded"))
            expect(opener).to_have_attribute("aria-expanded", "true")

            guide = branch(nav, "Guide")
            branch_control(guide).click()
            expect(caption(nav, "Alpha")).to_be_visible()
            child = branch(nav, "Child")
            branch_control(child).click()
            expect(caption(nav, "Child caption")).to_be_visible()
            check_caption_layout(nav, EXPANDED_CAPTIONS)
            if screenshot_dir:
                page.screenshot(path=str(screenshot_dir / "narrow.png"), full_page=True)

            closer = nav.locator("button.js-drawer-toggle")
            closer.click()
            expect(nav).not_to_have_class(re.compile("is-drawer-expanded"))
            expect(opener).to_have_attribute("aria-expanded", "false")

            page.goto(f"{base_url}/guide/child/deep/")
            opener = page.locator("button.has-icon.js-drawer-toggle").first
            opener.click()
            nav = page.locator("nav#drawer")
            expect(caption(nav, "Alpha")).to_be_visible()
            expect(caption(nav, "Child caption")).to_be_visible()
            expect(nav.locator("a[aria-current='page']")).to_have_text("Deep")
            check_caption_layout(nav, EXPANDED_CAPTIONS)
        finally:
            browser.close()


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("--screenshot-dir", type=Path)
    args = parser.parse_args()
    output = args.output.resolve()
    if not (output / "index.html").is_file():
        parser.error(f"{output} is not a dirhtml build")
    if args.screenshot_dir:
        args.screenshot_dir.mkdir(parents=True, exist_ok=True)

    handler = functools.partial(QuietHandler, directory=str(output))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base_url = f"http://127.0.0.1:{server.server_port}"
    try:
        check_desktop(base_url, args.screenshot_dir)
        check_narrow(base_url, args.screenshot_dir)
    finally:
        server.shutdown()
        server.server_close()
        thread.join()
    print("Ulwazi desktop and narrow Chromium checks passed.")


if __name__ == "__main__":
    main()
