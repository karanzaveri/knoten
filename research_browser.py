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
    page.click("text=Follow the shift")
    page.locator(".street-scene a[href='#dispatch']").click()
    page.wait_for_selector("#workspace select")
    for _ in range(2):
        page.click("#menu")
        assert page.get_attribute("#menu","aria-expanded")=="false"
        assert not page.locator(".section-label").first.is_visible()
        assert page.evaluate("""() => {
            const rail = document.querySelector("nav")
            return rail.scrollWidth === rail.clientWidth &&
                [...rail.querySelectorAll("a svg")].every(icon => {
                    const box = icon.getBoundingClientRect()
                    return Math.abs(box.left + box.width/2 - rail.clientWidth/2) < 1
                })
        }""")
        page.click("#menu")
        assert page.locator(".section-label").first.is_visible()
        page.click("#edition")
    page.select_option("#workspace select",index=3)
    page.wait_for_selector("text=Cost-optimized",state="attached")
    page.click("#pause")
    page.screenshot(path="docs/dispatch.png")
    for route,selector in [("research","text=5,819"),("hub","#goal"),("assistant","#prompt"),("market","text=49.93%"),("forecast","#workspace select"),("home","#canvas")]:
        page.evaluate("r=>location.hash=r",route)
        page.wait_for_selector(selector,timeout=14000)
        if route=="home":
            page.wait_for_selector(".ring")
            for _ in range(2):
                assert page.evaluate("""() => {
                    const ring = getComputedStyle(document.querySelector(".ring")).backgroundImage
                    const dots = [...document.querySelectorAll(".status-item .dot")]
                        .map(dot => getComputedStyle(dot).backgroundColor)
                    return new Set(dots).size === 4 && dots.every(color => ring.includes(color))
                }""")
                page.click("#edition")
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
