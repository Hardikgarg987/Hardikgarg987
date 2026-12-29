"""Public visitor checks. No accounts, uploads, live LLM calls or repository writes."""
import sys
from playwright.sync_api import sync_playwright

URLS = {
    "JGraphix": "https://github.com/Hardikgarg987/JGraphix/releases/latest",
    "ClariFi": "https://clarifi-doo2.onrender.com/",
    "TechCorp": "https://techcorp-ai-support-djpn.onrender.com/",
    "TruthEngine": "https://truth-engine-43dl.onrender.com/",
    "MazeSolver": "https://maze-solver-beta.vercel.app/",
}


def check(page, project):
    page.set_default_timeout(90000)
    response = page.goto(URLS[project], wait_until="domcontentloaded")
    assert response and response.ok, response
    if project == "JGraphix":
        release = page.request.get("https://api.github.com/repos/Hardikgarg987/JGraphix/releases/latest")
        assert release.ok
        jar = next(a for a in release.json()["assets"] if a["name"].endswith(".jar"))
        asset = page.request.get(jar["browser_download_url"])
        assert asset.ok and asset.body().startswith(b"PK")
    elif project == "ClariFi":
        page.get_by_role("heading", name="Hear the difference.").wait_for()
        for name in ("input", "result"):
            data = page.request.get(URLS[project] + "example/" + name + ".wav")
            assert data.ok and data.body()[:4] == b"RIFF"
    elif project == "TechCorp":
        page.get_by_role("combobox", name="Choose a ticket").click()
        page.get_by_role("option", name="SLA violation").click()
        page.get_by_text("Escalate for review.", exact=False).wait_for()
    elif project == "TruthEngine":
        page.get_by_role("heading", name="Rs. 100 minimum order").wait_for()
        page.get_by_role("combobox").click()
        page.get_by_role("option", name="Free Cancellation Window").click()
        page.get_by_role("heading", name="10 minutes").wait_for()
    elif project == "MazeSolver":
        page.set_viewport_size({"width": 375, "height": 800})
        page.locator("#play").click()
        page.locator(".cell_path").first.wait_for()
        page.locator("#clear").click()
        assert page.locator(".cell_path").count() == 0


with sync_playwright() as engine:
    browser = engine.chromium.launch(channel="chrome")
    for attempt in range(2):
        tab = browser.new_page()
        try:
            check(tab, sys.argv[1])
            print(sys.argv[1], "passed")
            break
        except Exception as error:
            if attempt:
                raise
            print("Retrying once after", type(error).__name__)
        finally:
            tab.close()
    browser.close()
