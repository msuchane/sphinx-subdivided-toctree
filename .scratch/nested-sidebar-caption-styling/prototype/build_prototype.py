#!/usr/bin/env python3
"""Build a throwaway, self-contained caption-styling prototype from the real target build."""

# Two nested-caption variants, switchable via ?variant=, on a copy of the real installation page.

from pathlib import Path
import re

SOURCE = Path(
    "/home/marek.suchanek@canonical.com/dev/unified-ubuntu-documentation/"
    "docs/_build/installation/index.html"
)
OUTPUT = Path(__file__).with_name("index.html")

PROTOTYPE_STYLE = r"""
/* PROTOTYPE ONLY: deferred group inset and selected group-ending divider. */
body[data-prototype-variant="group-gap-hover"],
body[data-prototype-variant="group-dividers"] {
    --prototype-caption-color: color-mix(
        in srgb,
        var(--color-sidebar-caption-text) 85%,
        var(--color-sidebar-background)
    );
    --prototype-rule-color: color-mix(
        in srgb,
        var(--color-foreground-border) 70%,
        var(--color-sidebar-background)
    );
}

body[data-prototype-variant="group-gap-hover"] .sidebar-tree li.prototype-caption-group.prototype-group-hover::after {
    background: var(--prototype-rule-color);
    bottom: 0;
    content: "";
    left: 0;
    pointer-events: none;
    position: absolute;
    top: 0;
    width: 2px;
    z-index: 1;
}

body[data-prototype-variant="group-dividers"] .sidebar-tree li.prototype-caption-group-end::after {
    background-color: var(--color-background-border);
    bottom: 0;
    content: "";
    height: 1px;
    left: var(--sidebar-item-spacing-horizontal);
    pointer-events: none;
    position: absolute;
    right: var(--sidebar-item-spacing-horizontal);
    z-index: 1;
}

body[data-prototype-variant="group-gap-hover"] .sidebar-tree li.toctree-caption.prototype-caption-group:not(:first-child),
body[data-prototype-variant="group-dividers"] .sidebar-tree li.toctree-caption.prototype-caption-group:not(:first-child) {
    margin-top: var(--sidebar-item-spacing-vertical);
}

body[data-prototype-variant="group-gap-hover"] .sidebar-tree .toctree-caption .caption,
body[data-prototype-variant="group-dividers"] .sidebar-tree .toctree-caption .caption {
    color: var(--prototype-caption-color);
}

.prototype-switcher {
    align-items: center;
    background: #111;
    border: 1px solid #666;
    border-radius: 0.75rem;
    bottom: 1rem;
    box-shadow: 0 0.25rem 1rem #0008;
    color: #fff;
    display: flex;
    flex-wrap: wrap;
    font: 14px/1.3 system-ui, sans-serif;
    gap: 0.5rem;
    left: 50%;
    max-width: calc(100vw - 2rem);
    padding: 0.65rem;
    position: fixed;
    transform: translateX(-50%);
    z-index: 10000;
}
.prototype-switcher button {
    background: #2b2b2b;
    border: 1px solid #777;
    border-radius: 0.35rem;
    color: #fff;
    cursor: pointer;
    font: inherit;
    padding: 0.4rem 0.6rem;
}
.prototype-switcher button:hover,
.prototype-switcher button:focus-visible {
    background: #444;
}
.prototype-switcher__label {
    min-width: 12rem;
    text-align: center;
}
.prototype-switcher__label strong,
.prototype-switcher__label span {
    display: block;
}
.prototype-switcher__label strong {
    color: #ffb3c2;
    font-size: 11px;
    letter-spacing: 0.08em;
}
#prototype-state {
    flex-basis: 100%;
    text-align: center;
}
#prototype-report {
    display: none;
}
@media print {
    .prototype-switcher {
        display: none;
    }
}
"""

PROTOTYPE_BODY = r"""
<div class="prototype-switcher" role="group" aria-label="Caption prototype controls">
  <button id="prototype-previous" type="button" aria-label="Previous variant">←</button>
  <div class="prototype-switcher__label">
    <strong>THROWAWAY PROTOTYPE</strong>
    <span id="prototype-variant-label"></span>
  </div>
  <button id="prototype-next" type="button" aria-label="Next variant">→</button>
  <button id="prototype-theme" type="button"></button>
  <button id="prototype-long" type="button"></button>
  <span id="prototype-state"></span>
</div>
<pre id="prototype-report" aria-hidden="true"></pre>
<script>
(() => {
  const variants = [
    { key: "group-gap-hover", name: "Hover group insets with gaps" },
    { key: "group-dividers", name: "Group-ending horizontal dividers" },
  ];
  const longLabels = [
    "Advanced installation and options",
    "Extended troubleshooting and recovery",
    "Additional reference material",
    "Detailed conceptual explanation",
    "Further installation resources",
  ];
  const body = document.body;
  const captions = [...document.querySelectorAll(
    ".sidebar-tree .toctree-caption .caption"
  )];
  const report = document.getElementById("prototype-report");

  // Expose the real Disk encryption third-level group.
  const nestedToggle = document.getElementById("toctree-checkbox-2");
  if (nestedToggle) nestedToggle.checked = true;

  // Simulate helper-provided group classes; the flat list structure stays intact.
  let groupSerial = 0;
  function setActiveGroup(group) {
    document.querySelectorAll(".prototype-group-hover").forEach((item) => {
      item.classList.remove("prototype-group-hover");
    });
    if (!group) return;
    document.querySelectorAll(`[data-prototype-group="${group}"]`).forEach((item) => {
      item.classList.add("prototype-group-hover");
    });
  }
  document.querySelectorAll(".sidebar-tree ul").forEach((list) => {
    let group;
    let lastGroupItem;
    [...list.children].forEach((item) => {
      if (!item.matches("li")) return;
      if (item.classList.contains("toctree-caption")) {
        lastGroupItem?.classList.add("prototype-caption-group-end");
        group = ++groupSerial;
      }
      if (!group) return;
      item.classList.add("prototype-caption-group");
      item.dataset.prototypeGroup = group;
      lastGroupItem = item;
    });
    lastGroupItem?.classList.add("prototype-caption-group-end");
  });

  // Delegation plus closest() selects only the innermost captioned group.
  const sidebar = document.querySelector(".sidebar-tree");
  sidebar.addEventListener("mouseover", (event) => {
    // List gaps are neutral: never let them select an ancestor folder's group.
    if (event.target.matches("ul")) return;
    const item = event.target.closest("li.prototype-caption-group");
    setActiveGroup(item?.dataset.prototypeGroup);
  });
  sidebar.addEventListener("mouseleave", () => setActiveGroup(null));
  sidebar.addEventListener("focusin", (event) => {
    const item = event.target.closest("li.prototype-caption-group");
    setActiveGroup(item?.dataset.prototypeGroup);
  });
  sidebar.addEventListener("focusout", (event) => {
    if (!sidebar.contains(event.relatedTarget)) setActiveGroup(null);
  });

  function stateFromUrl() {
    const params = new URLSearchParams(window.location.search);
    const requested = params.get("variant");
    return {
      variant: variants.some((item) => item.key === requested) ? requested : "group-gap-hover",
      theme: params.get("theme") === "dark" ? "dark" : "light",
      long: params.get("long") === "1",
      hover: params.get("hover") || "",
    };
  }

  let state = stateFromUrl();

  function updateUrl() {
    const url = new URL(window.location.href);
    url.searchParams.set("variant", state.variant);
    url.searchParams.set("theme", state.theme);
    if (state.long) url.searchParams.set("long", "1");
    else url.searchParams.delete("long");
    if (state.hover) url.searchParams.set("hover", state.hover);
    else url.searchParams.delete("hover");
    window.history.replaceState(null, "", url.href);
  }

  function applyLabels() {
    captions.forEach((caption, index) => {
      const text = caption.querySelector(".caption-text");
      if (!text.dataset.originalLabel) text.dataset.originalLabel = text.textContent;
      text.textContent = state.long
        ? longLabels[index % longLabels.length]
        : text.dataset.originalLabel;
    });
  }

  function visibleCaptionMeasurements() {
    return captions.flatMap((caption, index) => {
      if (!caption.getClientRects().length) return [];
      const box = caption.getBoundingClientRect();
      const item = caption.parentElement;
      const itemBox = item.getBoundingClientRect();
      return [{
        index,
        label: caption.textContent.trim(),
        height: Number(box.height.toFixed(2)),
        width: Number(box.width.toFixed(2)),
        itemHeight: Number(itemBox.height.toFixed(2)),
        marginTop: Number(parseFloat(getComputedStyle(item).marginTop).toFixed(2)),
      }];
    });
  }

  function measureAgainstBaseline() {
    body.dataset.prototypeVariant = "baseline";
    const baseline = visibleCaptionMeasurements();
    body.dataset.prototypeVariant = state.variant;
    const variant = visibleCaptionMeasurements();
    const comparison = variant.map((item, index) => ({
      ...item,
      baselineHeight: baseline[index]?.height,
      heightDelta: Number((item.height - (baseline[index]?.height ?? item.height)).toFixed(2)),
      itemHeightDelta: Number((item.itemHeight - (baseline[index]?.itemHeight ?? item.itemHeight)).toFixed(2)),
      marginTopDelta: Number((item.marginTop - (baseline[index]?.marginTop ?? item.marginTop)).toFixed(2)),
    }));
    const hoveredGroups = [...new Set(
      [...document.querySelectorAll(".prototype-group-hover")].map(
        (item) => item.dataset.prototypeGroup
      )
    )];
    const visibleGroups = captions.flatMap((caption) => {
      if (!caption.getClientRects().length) return [];
      return [caption.parentElement.dataset.prototypeGroup];
    });
    const visibleDividerGroups = state.variant === "group-dividers"
      ? visibleGroups.filter((group) => {
          const end = document.querySelector(
            `.prototype-caption-group-end[data-prototype-group="${group}"]`
          );
          if (!end?.getClientRects().length) return false;
          const style = getComputedStyle(end, "::after");
          return style.content !== "none" && style.height === "1px";
        })
      : [];
    return {
      visibleCaptions: comparison.length,
      allHeightsUnchanged: comparison.every((item) => Math.abs(item.heightDelta) < 0.01),
      allItemHeightsUnchanged: comparison.every((item) => Math.abs(item.itemHeightDelta) < 0.01),
      addedGroupGaps: comparison.filter((item) => item.marginTopDelta > 0).length,
      visibleCaptionGroups: visibleGroups.length,
      visibleDividers: state.variant === "group-dividers" ? visibleDividerGroups.length : null,
      allVisibleGroupsHaveDividers: state.variant === "group-dividers"
        ? visibleDividerGroups.length === visibleGroups.length
        : null,
      hoveredGroups,
      hoveredGroupLabels: hoveredGroups.map((group) =>
        document.querySelector(
          `.toctree-caption[data-prototype-group="${group}"]`
        )?.textContent.trim()
      ),
      captions: comparison,
    };
  }

  function render() {
    body.dataset.prototypeVariant = state.variant;
    body.dataset.theme = state.theme;
    applyLabels();
    if (state.hover) {
      const link = state.hover === "deep"
        ? document.querySelector(
            '.sidebar-tree a[href="disk-encryption/encrypt-your-disk-with-tpm/"]'
          )
        : document.querySelector(
            ".sidebar-tree li.current-page > ul > li.toctree-l2 > a"
          );
      const item = link?.closest("li.prototype-caption-group");
      setActiveGroup(item?.dataset.prototypeGroup);
    }

    const variantIndex = variants.findIndex((item) => item.key === state.variant);
    const variant = variants[variantIndex];
    document.getElementById("prototype-variant-label").textContent =
      `${variantIndex + 1} / ${variants.length} — ${variant.name}`;
    document.getElementById("prototype-theme").textContent = `Theme: ${state.theme}`;
    document.getElementById("prototype-long").textContent =
      `Labels: ${state.long ? "long" : "original"}`;

    const measurements = measureAgainstBaseline();
    document.getElementById("prototype-state").textContent =
      `${measurements.visibleCaptions} visible captions · ` +
      (measurements.allHeightsUnchanged
        ? "all caption heights unchanged"
        : "HEIGHT CHANGED — inspect report") +
      (measurements.addedGroupGaps
        ? ` · ${measurements.addedGroupGaps} inter-group gaps`
        : "") +
      (measurements.visibleDividers === null
        ? ""
        : ` · ${measurements.visibleDividers}/${measurements.visibleCaptionGroups} visible group dividers`);
    report.textContent = JSON.stringify({ ...state, ...measurements }, null, 2);
    document.title = `Caption prototype: ${variant.name}`;
  }

  function cycle(direction) {
    const index = variants.findIndex((item) => item.key === state.variant);
    state.variant = variants[(index + direction + variants.length) % variants.length].key;
    updateUrl();
    render();
  }

  document.getElementById("prototype-previous").addEventListener("click", () => cycle(-1));
  document.getElementById("prototype-next").addEventListener("click", () => cycle(1));
  document.getElementById("prototype-theme").addEventListener("click", () => {
    state.theme = state.theme === "light" ? "dark" : "light";
    updateUrl();
    render();
  });
  document.getElementById("prototype-long").addEventListener("click", () => {
    state.long = !state.long;
    updateUrl();
    render();
  });
  document.addEventListener("keydown", (event) => {
    if (event.target.closest("input, textarea, [contenteditable]")) return;
    if (event.key === "ArrowLeft") cycle(-1);
    if (event.key === "ArrowRight") cycle(1);
  });

  // Keep the demonstration on the prototype page while retaining real collapse controls.
  document.querySelectorAll(".sidebar-tree a").forEach((link) => {
    link.addEventListener("click", (event) => event.preventDefault());
  });

  render();
  document.fonts.ready.then(render);
})();
</script>
"""


def inline_stylesheet(match: re.Match[str]) -> str:
    tag = match.group(0)
    href_match = re.search(r'href="([^"]+)"', tag)
    if not href_match:
        return tag
    href = href_match.group(1)
    if href.startswith(("https://", "http://")):
        return ""
    stylesheet = (SOURCE.parent / href.split("?", 1)[0]).resolve()
    if not stylesheet.exists():
        return f"<!-- Prototype skipped missing stylesheet: {href} -->"
    css = stylesheet.read_text(encoding="utf-8")
    return f'<style data-source="{stylesheet.name}">\n{css}\n</style>'


def build() -> None:
    html = SOURCE.read_text(encoding="utf-8")
    html = re.sub(
        r"<link\b[^>]*stylesheet[^>]*>",
        inline_stylesheet,
        html,
        flags=re.IGNORECASE,
    )
    html = re.sub(
        r"<script\b[^>]*>.*?</script>",
        "",
        html,
        flags=re.IGNORECASE | re.DOTALL,
    )
    html = re.sub(
        r"<body\b",
        '<body data-prototype-variant="group-gap-hover"',
        html,
        count=1,
        flags=re.IGNORECASE,
    )
    html = html.replace("</head>", f"<style>{PROTOTYPE_STYLE}</style>\n</head>")
    html = html.replace("</body>", f"{PROTOTYPE_BODY}\n</body>")
    OUTPUT.write_text(html, encoding="utf-8")
    print(f"Open {OUTPUT} in a browser.")
    print("Variants: ?variant=group-gap-hover, ?variant=group-dividers")


if __name__ == "__main__":
    build()
