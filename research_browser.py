from playwright.sync_api import sync_playwright
import sys
import os

with sync_playwright() as pw:
    browser=pw.chromium.launch(channel=os.getenv("BROWSER_CHANNEL","msedge"))
    page=browser.new_page(viewport={"width":1440,"height":920})
    errors=[]
    page.on("pageerror",lambda e: errors.append(str(e)))
    page.on("console",lambda e: print(e.text[:140]) if e.type=="error" else None)
    page.goto(sys.argv[1])
    page.wait_for_selector("#street",timeout=20000)
    page.wait_for_timeout(800)
    print(page.title(),page.inner_text("h1"),page.inner_text("#moving"),flush=True)
    page.screenshot(path="docs/landing.png")
    page.click("text=Compare dispatch policies")
    page.wait_for_selector("#workspace select")
    page.select_option("#workspace select",index=3)
    page.wait_for_selector("text=Cost-optimized",state="attached")
    page.click("#pause")
    page.screenshot(path="docs/dispatch.png")
    for route,selector in [("research","text=5,819"),("hub","#goal"),("assistant","#prompt"),("market","text=49.93%"),("forecast","#workspace select"),("home","#canvas")]:
        page.evaluate("r=>location.hash=r",route)
        page.wait_for_selector(selector,timeout=14000)
        if route=="assistant":
            page.fill("#prompt","Should we expand the voucher?")
            page.click("text=Investigate")
            page.wait_for_selector("#findings >> text=Stop the offer")
        print(route,flush=True)
    page.set_viewport_size({"width":390,"height":844})
    page.evaluate("location.hash='start'")
    page.wait_for_selector("#street")
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    assert not errors,errors
    browser.close()
