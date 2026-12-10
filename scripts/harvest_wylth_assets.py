import json
import urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright

OUT_DIR = Path("remotion-studio/public/wylth-assets")
CHROME_EXE = r"C:\Program Files\Google\Chrome\Application\chrome.exe"


def dismiss_popups(page) -> None:
    selectors = [
        "button:has-text('Accept')",
        "button:has-text('Accept All')",
        "button:has-text('Got it')",
        "button:has-text('Close')",
        "button:has-text('I Agree')",
        "[aria-label='Close']",
        ".cookie-accept",
        "#onetrust-accept-btn-handler",
    ]
    for sel in selectors:
        try:
            loc = page.locator(sel).first
            if loc.is_visible(timeout=400):
                loc.click(timeout=500)
                page.wait_for_timeout(200)
        except Exception:
            pass
    # Hide fixed cookie/chat overlays so captures stay spotless
    page.evaluate(
        """() => {
            document.querySelectorAll('[class*="cookie"], [id*="cookie"], [class*="chat"], [id*="intercom"], [id*="hubspot"], [class*="modal"]').forEach(el => {
                const st = getComputedStyle(el);
                if (st.position === 'fixed' || st.position === 'sticky') {
                    if (!el.closest('header') && !el.closest('nav')) {
                        el.style.display = 'none';
                    }
                }
            });
        }"""
    )


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    manifest = {"url": "https://www.wylth.com", "downloadedImages": [], "screenshots": []}

    with sync_playwright() as p:
        launch_kwargs = {"headless": True, "args": ["--disable-gpu", "--no-sandbox"]}
        if Path(CHROME_EXE).exists():
            launch_kwargs["executable_path"] = CHROME_EXE

        browser = p.chromium.launch(**launch_kwargs)
        context = browser.new_context(
            viewport={"width": 1440, "height": 900},
            device_scale_factor=2,
            ignore_https_errors=True,
        )
        page = context.new_page()
        page.goto("https://www.wylth.com", wait_until="networkidle", timeout=45000)
        page.wait_for_timeout(1500)
        dismiss_popups(page)

        # Scroll down gradually so lazy-loaded product UI images populate
        scroll_height = page.evaluate("() => document.body.scrollHeight")
        for y in range(0, min(scroll_height, 9000), 700):
            page.evaluate(f"window.scrollTo(0, {y})")
            page.wait_for_timeout(350)
        page.evaluate("window.scrollTo(0, 0)")
        page.wait_for_timeout(800)
        dismiss_popups(page)

        # 1. Capture official logo from header/navbar
        logo_saved = False
        for sel in ["header img", "nav img", "a[href='/'] img", "img[alt*='wylth' i]", "img[src*='logo' i]"]:
            try:
                loc = page.locator(sel).first
                if loc.is_visible(timeout=500):
                    box = loc.bounding_box()
                    if box and box["width"] > 20 and box["height"] > 10:
                        loc.screenshot(path=str(OUT_DIR / "wylth-logo.png"), omit_background=True)
                        manifest["screenshots"].append({"file": "wylth-logo.png", "selector": sel, "box": box})
                        logo_saved = True
                        break
            except Exception:
                pass

        if not logo_saved:
            for sel in ["header svg", "nav svg", "a[href='/'] svg"]:
                try:
                    loc = page.locator(sel).first
                    if loc.is_visible(timeout=500):
                        loc.screenshot(path=str(OUT_DIR / "wylth-logo.png"), omit_background=True)
                        manifest["screenshots"].append({"file": "wylth-logo.png", "selector": sel})
                        logo_saved = True
                        break
                except Exception:
                    pass

        # 2. Capture full viewport hero & key scroll sections
        hero_path = OUT_DIR / "hero-platform.png"
        page.screenshot(path=str(hero_path))
        manifest["screenshots"].append({"file": "hero-platform.png", "scrollY": 0})

        # Collect all visible large images / product UI graphics on page
        imgs = page.evaluate(
            """() => {
                return Array.from(document.querySelectorAll('img')).map((img, i) => {
                    const r = img.getBoundingClientRect();
                    return {
                        idx: i,
                        src: img.currentSrc || img.src || '',
                        alt: img.alt || '',
                        natW: img.naturalWidth,
                        natH: img.naturalHeight,
                        w: Math.round(r.width),
                        h: Math.round(r.height),
                        top: Math.round(r.top + window.scrollY)
                    };
                }).filter(x => x.src && (x.natW >= 240 || x.w >= 240));
            }"""
        )

        # Download direct high-res image assets & capture element screenshots of major UI visuals
        seen_urls = set()
        img_counter = 1
        for item in imgs:
            src = item["src"]
            if src in seen_urls or src.startswith("data:"):
                continue
            seen_urls.add(src)
            ext = ".png"
            lower = src.lower().split("?")[0]
            if lower.endswith(".webp"):
                ext = ".webp"
            elif lower.endswith(".jpg") or lower.endswith(".jpeg"):
                ext = ".jpg"
            elif lower.endswith(".svg"):
                ext = ".svg"

            out_file = OUT_DIR / f"web-asset-{img_counter:02d}{ext}"
            try:
                req = urllib.request.Request(src, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, timeout=12) as resp:
                    data = resp.read()
                out_file.write_bytes(data)
                item["savedAs"] = out_file.name
                manifest["downloadedImages"].append(item)
                img_counter += 1
            except Exception as exc:
                item["error"] = str(exc)
                manifest["downloadedImages"].append(item)

        # Capture crisp section screenshots at key scroll bands (dashboards / features / mobile app)
        section_offsets = [650, 1400, 2200, 3000, 3800]
        for s_idx, y_off in enumerate(section_offsets, start=1):
            if y_off < scroll_height - 300:
                page.evaluate(f"window.scrollTo(0, {y_off})")
                page.wait_for_timeout(500)
                fname = f"section-{s_idx:02d}.png"
                page.screenshot(path=str(OUT_DIR / fname))
                manifest["screenshots"].append({"file": fname, "scrollY": y_off})

        # Discover nav/product links for quick info
        links = page.evaluate(
            """() => Array.from(document.querySelectorAll('a[href]')).map(a => ({
                text: (a.innerText || '').trim(),
                href: a.href
            })).filter(l => l.href.includes('wylth.com') && l.text.length > 0).slice(0, 30)"""
        )
        manifest["links"] = links
        manifest["title"] = page.title()
        browser.close()

    (OUT_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Harvested {len(manifest['downloadedImages'])} web assets and {len(manifest['screenshots'])} screenshots into {OUT_DIR}")


if __name__ == "__main__":
    main()
