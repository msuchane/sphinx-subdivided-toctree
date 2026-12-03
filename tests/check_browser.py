"""Check a positive dirhtml fixture in desktop and mobile Chromium layouts.

Usage: python tests/check_browser.py {canonical,ulwazi} ENABLED_BUILD DISABLED_BUILD
Both builds must use dirhtml; DISABLED_BUILD sets subdivided_toctree_css = False.
Requires Playwright and Chromium. CHROMIUM overrides executable discovery.
"""

import argparse
import functools
import http.server
import os
import re
import shutil
import threading
from contextlib import contextmanager
from pathlib import Path

from fixture_captions import CHILD_CAPTION, HIDDEN_CAPTION, OMEGA_CAPTION

try:
    from playwright.sync_api import Error as PlaywrightError
    from playwright.sync_api import expect, sync_playwright
except ImportError as error:
    raise SystemExit(
        "Browser checks unavailable: Playwright is not installed. Install the "
        "development dependencies and run this script manually before release."
    ) from error

THEMES = {
    "canonical": {
        "sidebar": ".sidebar-tree",
        "layout_container": ".sidebar-scroll",
        "branch_control": ":scope > label",
        "branch_checkbox": ":scope > input.toctree-checkbox",
        "divider_left": 16,
        "divider_right": 16,
        "divider_colors": {
            "light": "rgb(238, 235, 238)",
            "dark": "rgb(48, 51, 53)",
        },
        "native_caption_margin": 16,
    },
    "ulwazi": {
        "sidebar": "nav#drawer",
        "layout_container": ".p-side-navigation__drawer",
        "branch_control": ":scope > .nav-item > label",
        "branch_checkbox": ":scope > .nav-item > input.toctree-checkbox",
        "divider_left": 19,
        "divider_right": 0,
        "divider_colors": {
            "light": "rgba(0, 0, 0, 0.1)",
            "dark": "rgba(255, 255, 255, 0.1)",
        },
        "native_caption_margin": 8,
    },
}


EXPANDED_CAPTIONS = [
    "Root caption",
    "Alpha",
    OMEGA_CAPTION,
    HIDDEN_CAPTION,
    CHILD_CAPTION,
    "Sibling caption",
]

LONG_CAPTIONS = [OMEGA_CAPTION, HIDDEN_CAPTION, CHILD_CAPTION]


def caption(nav, text):
    return nav.locator("span.caption-text").filter(
        has_text=re.compile(f"^{re.escape(text)}$")
    )


def branch(nav, title):
    link = nav.locator("a.reference.internal").filter(
        has_text=re.compile(f"^{re.escape(title)}$")
    )
    return link.first.locator("xpath=ancestor::li[1]")


def current_link(nav, theme):
    selector = (
        "a.current.reference" if theme == "canonical" else "a[aria-current='page']"
    )
    return nav.locator(selector)


def branch_control(item, theme):
    return item.locator(THEMES[theme]["branch_control"])


def branch_checkbox(item, theme):
    return item.locator(THEMES[theme]["branch_checkbox"])


def open_mobile_drawer(page, theme):
    if theme == "canonical":
        opener = page.locator("label.nav-overlay-icon")
        expect(opener).to_be_visible()
        opener.click()
        expect(page.locator("#__navigation")).to_be_checked()
    else:
        opener = page.locator("button.has-icon.js-drawer-toggle").first
        expect(opener).to_be_visible()
        expect(opener).to_have_attribute("aria-expanded", "false")
        opener.click()
        expect(page.locator("nav#drawer")).to_have_class(
            re.compile("is-drawer-expanded")
        )
        expect(opener).to_have_attribute("aria-expanded", "true")
    page.wait_for_function(
        """selector => {
            const element = document.querySelector(selector);
            return element && Math.abs(element.getBoundingClientRect().left) < 1;
        }""",
        arg=THEMES[theme]["layout_container"],
    )


def close_mobile_drawer(page, theme):
    if theme == "canonical":
        # Click outside the 15rem drawer; the overlay's center is covered by it.
        page.locator("label.sidebar-overlay").click(position={"x": 350, "y": 100})
        expect(page.locator("#__navigation")).not_to_be_checked()
    else:
        opener = page.locator("button.has-icon.js-drawer-toggle").first
        page.locator("nav#drawer button.js-drawer-toggle").click()
        expect(page.locator("nav#drawer")).not_to_have_class(
            re.compile("is-drawer-expanded")
        )
        expect(opener).to_have_attribute("aria-expanded", "false")


def check_caption_layout(page, theme, captions):
    nav = page.locator(THEMES[theme]["sidebar"])
    container = page.locator(THEMES[theme]["layout_container"])
    assert container.evaluate(
        "element => element.scrollWidth <= element.clientWidth + 1"
    )
    container_box = container.bounding_box()
    assert container_box is not None
    for text in captions:
        item = caption(nav, text)
        expect(item).to_be_visible()
        assert (
            item.evaluate("element => getComputedStyle(element).whiteSpace")
            != "nowrap"
        )
        box = item.bounding_box()
        assert box is not None and box["height"] > 0
        assert box["x"] >= container_box["x"] - 1
        assert box["x"] + box["width"] <= (
            container_box["x"] + container_box["width"] + 1
        )


def divider_metrics(item):
    return item.evaluate(
        """element => {
            const style = getComputedStyle(element, "::after");
            const box = element.getBoundingClientRect();
            return {
                background: style.backgroundColor,
                bottom: parseFloat(style.bottom),
                content: style.content,
                height: parseFloat(style.height),
                left: parseFloat(style.left),
                pointerEvents: style.pointerEvents,
                right: parseFloat(style.right),
                itemBottom: box.bottom,
                itemLeft: box.left,
                itemRight: box.right,
            };
        }"""
    )


def check_divider(item, theme):
    expect(item).to_be_visible()
    metrics = divider_metrics(item)
    assert metrics["content"] not in ("none", "normal")
    assert metrics["height"] == 1
    assert metrics["bottom"] == 0
    assert metrics["left"] == THEMES[theme]["divider_left"]
    assert metrics["right"] == THEMES[theme]["divider_right"]
    assert metrics["pointerEvents"] == "none"
    assert metrics["background"] not in ("transparent", "rgba(0, 0, 0, 0)")
    divider_left = metrics["itemLeft"] + metrics["left"]
    divider_right = metrics["itemRight"] - metrics["right"]
    assert divider_right > divider_left
    return metrics


def check_no_divider(item):
    expect(item).to_be_visible()
    content = item.evaluate("element => getComputedStyle(element, '::after').content")
    assert content in ("none", "normal")


def check_divider_before(item, following, theme):
    metrics = check_divider(item, theme)
    following_box = following.bounding_box()
    assert following_box is not None
    assert metrics["itemBottom"] <= following_box["y"] + 1


def check_caption_divider_alignment(nav, text, item, theme):
    caption_box = caption(nav, text).bounding_box()
    assert caption_box is not None
    metrics = check_divider(item, theme)
    divider_left = metrics["itemLeft"] + metrics["left"]
    assert abs(divider_left - caption_box["x"]) <= 1


def check_dividers(page, theme):
    nav = page.locator(THEMES[theme]["sidebar"])
    markers = nav.locator("li.submenu-caption-group-end:visible")
    expect(markers).to_have_count(5)

    dividers = nav.locator("li.submenu-caption-group-end:not(:last-child):visible")
    expect(dividers).to_have_count(2)
    for index in range(dividers.count()):
        check_divider(dividers.nth(index), theme)

    final_markers = nav.locator("li.submenu-caption-group-end:last-child:visible")
    expect(final_markers).to_have_count(3)
    for index in range(final_markers.count()):
        check_no_divider(final_markers.nth(index))

    # Omega and Hidden caption are adjacent captioned groups. Four's divider
    # must remain between the final Omega entry and the following caption.
    four = branch(nav, "Four")
    following = four.locator("xpath=following-sibling::li[1]")
    expect(following).to_have_class(re.compile("toctree-caption"))
    expect(following).to_have_text(HIDDEN_CAPTION)
    check_divider_before(four, following, theme)

    # Ulwazi's caption padding and divider inset both remain 1.1875rem.
    check_caption_divider_alignment(nav, OMEGA_CAPTION, four, theme)


def set_color_scheme(page, theme, scheme):
    if theme == "canonical":
        page.evaluate("scheme => document.body.dataset.theme = scheme", scheme)
    else:
        page.evaluate(
            """scheme => {
                document.body.classList.toggle('is-dark', scheme === 'dark');
                document.body.classList.toggle('is-light', scheme === 'light');
            }""",
            scheme,
        )


def check_divider_colors(page, theme):
    nav = page.locator(THEMES[theme]["sidebar"])
    marker = branch(nav, "Four")
    for scheme, expected in THEMES[theme]["divider_colors"].items():
        set_color_scheme(page, theme, scheme)
        assert check_divider(marker, theme)["background"] == expected
    set_color_scheme(page, theme, "light")


def check_hover_and_focus(page, link):
    before = link.evaluate("element => getComputedStyle(element).backgroundColor")
    link.hover()
    after = link.evaluate("element => getComputedStyle(element).backgroundColor")
    assert after != before, (before, after)

    # Enter keyboard modality first; otherwise Vanilla applies its
    # :focus:not(:focus-visible) rule and intentionally removes the outline.
    page.keyboard.press("Tab")
    link.focus()
    outline = link.evaluate(
        """element => {
            const style = getComputedStyle(element);
            return {style: style.outlineStyle, width: parseFloat(style.outlineWidth)};
        }"""
    )
    assert outline["style"] != "none", outline
    assert outline["width"] > 0, outline


def check_enabled_interactions(page, theme):
    nav = page.locator(THEMES[theme]["sidebar"])
    item = branch(nav, "Custom two")
    check_hover_and_focus(page, item.locator("a.reference").first)
    check_divider(item, theme)


def check_current_indicator(page, theme):
    nav = page.locator(THEMES[theme]["sidebar"])
    item = branch(nav, "Deep")
    link = current_link(nav, theme)
    expect(link).to_have_text("Deep")
    if theme == "canonical":
        indicator = item.evaluate(
            """element => {
                const style = getComputedStyle(element);
                return {style: style.borderLeftStyle, width: parseFloat(style.borderLeftWidth)};
            }"""
        )
    else:
        indicator = link.evaluate(
            """element => {
                const style = getComputedStyle(element, '::before');
                return {style: style.position, width: parseFloat(style.width)};
            }"""
        )
        assert indicator["style"] == "absolute"
    assert indicator["width"] == (2 if theme == "canonical" else 3)
    check_no_divider(item)


def check_long_captions(page, theme):
    nav = page.locator(THEMES[theme]["sidebar"])
    short_box = caption(nav, "Alpha").bounding_box()
    assert short_box is not None
    for text in LONG_CAPTIONS:
        item = caption(nav, text)
        expect(item).to_be_visible()
        wrapped_box = item.bounding_box()
        assert wrapped_box is not None
        assert wrapped_box["height"] > short_box["height"]

    check_caption_layout(page, theme, EXPANDED_CAPTIONS)

    caption_box = caption(nav, OMEGA_CAPTION).bounding_box()
    assert caption_box is not None
    metrics = check_divider(branch(nav, "Four"), theme)
    divider_top = metrics["itemBottom"] - metrics["height"]
    assert caption_box["y"] + caption_box["height"] <= divider_top

    check_divider_before(
        branch(nav, "Four"), caption(nav, HIDDEN_CAPTION), theme
    )


def check_enabled_output(page, base_url, theme, mobile):
    page.goto(f"{base_url}/unrelated/")
    if mobile:
        open_mobile_drawer(page, theme)
    nav = page.locator(THEMES[theme]["sidebar"])
    expect(caption(nav, "Root caption")).to_be_visible()
    expect(caption(nav, "Alpha")).to_be_hidden()
    expect(caption(nav, CHILD_CAPTION)).to_be_hidden()
    expect(caption(nav, "Sibling caption")).to_be_hidden()
    expect(branch(nav, "One")).to_be_hidden()
    expect(branch(nav, "Deep")).to_be_hidden()
    expect(branch(nav, "Sibling leaf")).to_be_hidden()

    guide = branch(nav, "Guide")
    expect(branch_checkbox(guide, theme)).not_to_be_checked()
    branch_control(guide, theme).click()
    expect(branch_checkbox(guide, theme)).to_be_checked()
    expect(caption(nav, "Alpha")).to_be_visible()
    expect(caption(nav, OMEGA_CAPTION)).to_be_visible()
    expect(caption(nav, HIDDEN_CAPTION)).to_be_visible()
    expect(branch(nav, "One")).to_be_visible()

    child = branch(nav, "Child")
    branch_control(child, theme).click()
    expect(branch_checkbox(child, theme)).to_be_checked()
    expect(caption(nav, CHILD_CAPTION)).to_be_visible()
    expect(branch(nav, "Deep")).to_be_visible()

    sibling = branch(nav, "Sibling")
    expect(branch_checkbox(sibling, theme)).not_to_be_checked()
    branch_control(sibling, theme).click()
    expect(caption(nav, "Sibling caption")).to_be_visible()
    expect(branch(nav, "Sibling leaf")).to_be_visible()
    expect(caption(nav, "Alpha")).to_be_visible()
    expect(caption(nav, CHILD_CAPTION)).to_be_visible()

    check_caption_layout(page, theme, EXPANDED_CAPTIONS)
    check_dividers(page, theme)
    check_divider_colors(page, theme)
    check_enabled_interactions(page, theme)
    check_long_captions(page, theme)
    if mobile:
        close_mobile_drawer(page, theme)

    page.goto(f"{base_url}/guide/child/deep/")
    if mobile:
        open_mobile_drawer(page, theme)
    nav = page.locator(THEMES[theme]["sidebar"])
    expect(branch_checkbox(branch(nav, "Guide"), theme)).to_be_checked()
    expect(branch_checkbox(branch(nav, "Child"), theme)).to_be_checked()
    expect(caption(nav, "Alpha")).to_be_visible()
    expect(caption(nav, CHILD_CAPTION)).to_be_visible()
    expect(current_link(nav, theme)).to_have_text("Deep")
    check_current_indicator(page, theme)


def check_css_disabled(page, base_url, theme, mobile):
    page.goto(f"{base_url}/unrelated/")
    if mobile:
        open_mobile_drawer(page, theme)
    expect(page.locator("link[href*='subdivided_toctree.css']")).to_have_count(0)
    nav = page.locator(THEMES[theme]["sidebar"])
    branch_control(branch(nav, "Guide"), theme).click()
    branch_control(branch(nav, "Child"), theme).click()
    expect(caption(nav, "Alpha")).to_be_visible()
    expect(caption(nav, CHILD_CAPTION)).to_be_visible()

    markers = nav.locator("li.submenu-caption-group-end:visible")
    expect(markers).to_have_count(4)
    for index in range(markers.count()):
        content = markers.nth(index).evaluate(
            "element => getComputedStyle(element, '::after').content"
        )
        assert content in ("none", "normal")

    native_caption = caption(nav, "Alpha").locator("xpath=..")
    margin_top = native_caption.evaluate(
        "element => parseFloat(getComputedStyle(element).marginTop)"
    )
    assert margin_top == THEMES[theme]["native_caption_margin"]
    check_caption_layout(
        page,
        theme,
        ["Root caption", "Alpha", OMEGA_CAPTION, HIDDEN_CAPTION, CHILD_CAPTION],
    )
    check_hover_and_focus(
        page, branch(nav, "Custom two").locator("a.reference").first
    )
    if mobile:
        close_mobile_drawer(page, theme)


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


@contextmanager
def serve_dirhtml(output):
    handler = functools.partial(QuietHandler, directory=str(output))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


def chromium_executable():
    return (
        os.environ.get("CHROMIUM")
        or shutil.which("chromium")
        or shutil.which("chromium-browser")
        or shutil.which("google-chrome")
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("theme", choices=THEMES)
    parser.add_argument("enabled_output", type=Path)
    parser.add_argument("css_disabled_output", type=Path)
    parser.add_argument("--screenshot-dir", type=Path)
    args = parser.parse_args()
    output = args.enabled_output.resolve()
    css_disabled_output = args.css_disabled_output.resolve()
    for build in (output, css_disabled_output):
        if not (build / "index.html").is_file():
            parser.error(f"{build} is not a dirhtml build")
    if args.screenshot_dir:
        args.screenshot_dir.mkdir(parents=True, exist_ok=True)

    with (
        serve_dirhtml(output) as base_url,
        serve_dirhtml(css_disabled_output) as css_disabled_base_url,
        sync_playwright() as playwright,
    ):
        try:
            browser = playwright.chromium.launch(
                executable_path=chromium_executable(),
                headless=True,
                args=["--no-sandbox"],
            )
        except PlaywrightError as error:
            raise SystemExit(
                "Browser checks unavailable: Chromium could not start. Set "
                "CHROMIUM to a working executable or install Playwright's "
                f"Chromium, then run this script manually. Details: {error}"
            ) from error
        try:
            for name, width, height in [
                ("desktop", 1280, 900),
                ("mobile", 390, 844),
            ]:
                page = browser.new_page(viewport={"width": width, "height": height})
                check_enabled_output(
                    page, base_url, args.theme, mobile=name == "mobile"
                )
                if args.screenshot_dir:
                    page.screenshot(
                        path=str(args.screenshot_dir / f"{args.theme}-{name}.png"),
                        full_page=True,
                    )
                check_css_disabled(
                    page,
                    css_disabled_base_url,
                    args.theme,
                    mobile=name == "mobile",
                )
                page.close()
        finally:
            browser.close()
    print(
        f"{args.theme} desktop and mobile Chromium checks passed, "
        "including CSS-disabled output."
    )


if __name__ == "__main__":
    main()
