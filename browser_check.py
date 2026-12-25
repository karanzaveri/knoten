from playwright.sync_api import sync_playwright
import os

with sync_playwright() as p:
    browser=p.chromium.launch(channel=os.getenv("BROWSER_CHANNEL","msedge"))
    tab=browser.new_page(viewport=dict(width=1480,height=1030))
    errors=[]
    tab.on("pageerror",lambda e: errors.append(str(e)))
    tab.on("console",lambda m: print(m.text[:180]) if m.type=="error" else None)
    tab.goto(os.getenv("DEMO_URL","http://127.0.0.1:8530"))
    def ready():
        tab.wait_for_selector("#workspace:not(.busy) h1",timeout=15000)
        tab.wait_for_timeout(200)
        assert not errors,errors
    for name in "home live market network hub forecast twin customer causal policy commercial catalog assistant quality incident architecture".split():
        print(name,flush=True)
        tab.evaluate("key=>location.hash=key",name)
        tab.wait_for_timeout(140)
        ready()
        if name in ("home","hub"):
            tab.screenshot(path="docs/"+name+".png")
        if name=="hub":
            tab.select_option("#goal","coverage")
            tab.click("#closure")
            tab.click("text=Compare plan")
            ready()
            assert tab.is_checked("#closure")
        if name=="assistant":
            tab.click("text=How many orders in Berlin?")
            tab.wait_for_selector("#answer code")
            assert "417" in tab.inner_text("#answer")
    tab.set_viewport_size(dict(width=390,height=844))
    tab.goto(tab.url.split("#")[0]+"#home")
    tab.wait_for_timeout(600)
    ready()
    assert tab.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert tab.locator("button:not([aria-label])").evaluate_all("bs=>bs.every(b=>b.innerText.trim())")
    browser.close()
