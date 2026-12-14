"""Export a single MathSketch plate with the local Chromium runtime."""
import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--layout", choices=["A", "B", "C"], default="A")
    parser.add_argument("--theme", choices=["color", "print"], default="color")
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    if args.out.suffix.lower() != ".png":
        parser.error("--out must end in .png")
    url = Path(__file__).with_name("index.html").resolve().as_uri()
    with sync_playwright() as runtime:
        browser = runtime.chromium.launch()
        page = browser.new_page(viewport={"width": 1600, "height": 1200}, device_scale_factor=1)
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("requestfailed", lambda request: errors.append(request.url))
        page.goto(f"{url}?layout={args.layout}&theme={args.theme}")
        page.evaluate("document.fonts.ready.then(() => true)")
        if errors or page.locator('body[data-ready="true"]').count() != 1:
            raise RuntimeError("Rendering failed: " + ", ".join(errors))
        overflow = page.evaluate("""() => {
          const area = document.querySelector('article').getBoundingClientRect();
          return [...document.querySelectorAll('h1,h2,section,svg,.steps,.observe,.result,p,aside,footer')]
            .filter(node => {
              const r=node.getBoundingClientRect();
              return r.left<95.5 || r.right>1504.5 || r.top<71.5 || r.bottom>1128.5 ||
                (node.closest('article') && (r.top<area.top-0.5 || r.bottom>area.bottom+0.5)) ||
                (node.matches('section') && node.scrollWidth>node.clientWidth+1);
            }).map(node=>node.className || node.tagName);
        }""")
        if overflow:
            raise RuntimeError(f"Layout exceeds safe area: {overflow}")
        args.out.parent.mkdir(parents=True, exist_ok=True)
        page.screenshot(path=str(args.out), type="png")
        browser.close()


if __name__ == "__main__":
    main()
