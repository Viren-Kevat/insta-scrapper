import sys
import streamlit as st
import asyncio
import pandas as pd
import re
import os
import json
from datetime import datetime
from playwright.async_api import async_playwright

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

st.set_page_config(
    page_title="LeadHunter",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&family=Unbounded:wght@400;700;900&display=swap');

*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

html, body, .stApp {
    background: #05070f !important;
    color: #c9d1e0 !important;
    font-family: 'IBM Plex Mono', monospace !important;
}
::selection{
background: #00f5a0 !important;
color:   #05070f !important;
}
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 2rem 3rem !important; max-width: 1300px !important; }

.hero {
    text-align: center;
    padding: 2.5rem 0 2rem;
    margin-bottom: 2rem;
    position: relative;
}
.hero::after {
    content: '';
    display: block;
    height: 1px;
    background: linear-gradient(90deg, transparent, #00f5a0 30%, #00d9f5 70%, transparent);
    margin-top: 2rem;
}
.hero h1 {
    font-family: 'Unbounded', sans-serif;
    font-size: 3rem;
    font-weight: 900;
    color: #00f5a0;
    letter-spacing: -2px;
    text-shadow: 0 0 40px rgba(0,245,160,0.3);
}
.hero .sub {
    color: #3a4a5c;
    font-size: 0.72rem;
    margin-top: 0.5rem;
    letter-spacing: 0.2em;
    text-transform: uppercase;
}

.tag {
    font-size: 0.6rem;
    letter-spacing: 0.25em;
    color: #00f5a0;
    text-transform: uppercase;
    margin-bottom: 0.4rem;
    opacity: 0.7;
}

[data-testid="column"] {
    background: #080c18 !important;
    border: 1px solid #0f1e2e !important;
    border-radius: 12px !important;
    padding: 1.5rem !important;
}

.stTextInput > div > div > input,
.stSelectbox > div > div > div,
.stMultiSelect > div > div > div {
    background: #050810 !important;
    border: 1px solid #0f1e2e !important;
    border-radius: 6px !important;
    color: #c9d1e0 !important;
    font-family: 'IBM Plex Mono', monospace !important;
    font-size: 0.82rem !important;
}
.stTextInput > div > div > input:focus {
    border-color: #00f5a0 !important;
    box-shadow: 0 0 0 1px rgba(0,245,160,0.2) !important;
}
.stMultiSelect span[data-baseweb="tag"] {
    background: #051a13 !important;
    border: 1px solid #00f5a0 !important;
    color: #00f5a0 !important;
    font-size: 0.72rem !important;
}
.stTextInput label, .stSelectbox label, .stMultiSelect label,
.stSlider label, .stNumberInput label {
    color: #3a4a5c !important;
    font-family: 'IBM Plex Mono', monospace !important;
    font-size: 0.72rem !important;
}

.stButton > button {
    width: 100%;
    background: #00f5a0 !important;
    color: #05070f !important;
    border: none !important;
    border-radius: 8px !important;
    padding: 0.8rem !important;
    font-family: 'Unbounded', sans-serif !important;
    font-weight: 700 !important;
    font-size: 0.82rem !important;
    letter-spacing: 0.05em !important;
    margin-top: 0.75rem !important;
    transition: all 0.15s !important;
}
.stButton > button:hover { background: #00d987 !important; transform: translateY(-1px) !important; }

.stProgress > div > div {
    background: linear-gradient(90deg, #00f5a0, #00d9f5) !important;
}

.metrics {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 0.75rem;
    margin: 1.5rem 0;
}
.m-card {
    background: #080c18;
    border: 1px solid #0f1e2e;
    border-radius: 8px;
    padding: 1rem;
    text-align: center;
}
.m-card .num {
    font-family: 'Unbounded', sans-serif;
    font-size: 1.8rem;
    font-weight: 900;
    color: #00f5a0;
}
.m-card .lbl {
    font-size: 0.6rem;
    color: #3a4a5c;
    text-transform: uppercase;
    letter-spacing: 0.15em;
    margin-top: 0.2rem;
}

.logbox {
    background: #030509;
    border: 1px solid #0f1e2e;
    border-left: 2px solid #00f5a0;
    border-radius: 6px;
    padding: 0.9rem 1.1rem;
    font-size: 0.7rem;
    max-height: 220px;
    overflow-y: auto;
    line-height: 2;
}
.ok   { color: #00f5a0; }
.err  { color: #ff4d6d; }
.inf  { color: #00d9f5; }
.warn { color: #f5a700; }

.stDataFrame { border: 1px solid #0f1e2e !important; border-radius: 8px !important; overflow: hidden !important; }
.stDataFrame thead th { background: #080c18 !important; color: #00f5a0 !important; font-size: 0.68rem !important; }
.stDataFrame tbody td { background: #05070f !important; color: #6b7a8d !important; font-size: 0.72rem !important; }

.stDownloadButton > button {
    background: #080c18 !important;
    border: 1px solid #00f5a0 !important;
    color: #00f5a0 !important;
    font-family: 'IBM Plex Mono', monospace !important;
    font-size: 0.75rem !important;
}

.badge {
    display: inline-block;
    font-size: 0.68rem;
    padding: 0.25rem 0.7rem;
    border-radius: 20px;
    margin: 0.4rem 0 1rem;
}
.b-ok   { background: #051a13; border: 1px solid #00f5a0; color: #00f5a0; }
.b-warn { background: #1a1005; border: 1px solid #f5a700; color: #f5a700; }

hr { border-color: #0f1e2e !important; margin: 1.25rem 0 !important; }
</style>
""", unsafe_allow_html=True)

# ── Constants ──────────────────────────────────────────────────────────────────
SESSION_FILE = "google_session.json"

COUNTRIES = {
    "India": {
        "Mumbai": (19.0760, 72.8777),
        "Delhi": (28.6139, 77.2090),
        "Bangalore": (12.9716, 77.5946),
        "Hyderabad": (17.3850, 78.4867),
        "Chennai": (13.0827, 80.2707),
        "Kolkata": (22.5726, 88.3639),
        "Pune": (18.5204, 73.8567),
        "Ahmedabad": (23.0225, 72.5714),
        "Jaipur": (26.9124, 75.7873),
        "Surat": (21.1702, 72.8311),
    },
    "United States": {
        "New York": (40.7128, -74.0060),
        "Los Angeles": (34.0522, -118.2437),
        "Chicago": (41.8781, -87.6298),
        "Houston": (29.7604, -95.3698),
        "Miami": (25.7617, -80.1918),
        "Seattle": (47.6062, -122.3321),
        "Austin": (30.2672, -97.7431),
        "Boston": (42.3601, -71.0589),
        "Denver": (39.7392, -104.9903),
        "Dallas": (32.7767, -96.7970),
    },
    "United Kingdom": {
        "London": (51.5074, -0.1278),
        "Manchester": (53.4808, -2.2426),
        "Birmingham": (52.4862, -1.8904),
        "Glasgow": (55.8642, -4.2518),
        "Edinburgh": (55.9533, -3.1883),
    },
    "Canada": {
        "Toronto": (43.6532, -79.3832),
        "Vancouver": (49.2827, -123.1207),
        "Montreal": (45.5017, -73.5673),
        "Calgary": (51.0447, -114.0719),
    },
    "Australia": {
        "Sydney": (-33.8688, 151.2093),
        "Melbourne": (-37.8136, 144.9631),
        "Brisbane": (-27.4698, 153.0251),
        "Perth": (-31.9505, 115.8605),
    },
    "UAE": {
        "Dubai": (25.2048, 55.2708),
        "Abu Dhabi": (24.4539, 54.3773),
        "Sharjah": (25.3462, 55.4211),
    },
}

# ── Helpers ────────────────────────────────────────────────────────────────────
def parse_ig_handle(url: str) -> str:
    m = re.search(r'instagram\.com/([A-Za-z0-9_.]+)', url)
    if not m:
        return ""
    handle = m.group(1)
    skip = {
        "p","explore","accounts","reels","stories","share","tv","reel",
        "about","blog","help","legal","privacy","safety","direct","a","_n"
    }
    if handle.lower() in skip or len(handle) < 3:
        return ""
    return handle

def extract_email(text: str) -> str:
    m = re.search(r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+', text)
    return m.group(0) if m else ""

def extract_phone(text: str) -> str:
    m = re.search(r'(\+?\d[\d\s\-().]{8,}\d)', text)
    return m.group(0).strip() if m else ""

def session_exists() -> bool:
    return os.path.exists(SESSION_FILE) and os.path.getsize(SESSION_FILE) > 10

# ── CAPTCHA verification (visible browser) ────────────────────────────────────
async def run_verify_session(log_cb, status_cb):
    async with async_playwright() as p:
        log_cb("inf", "Launching visible browser...")
        browser = await p.chromium.launch(
            headless=False,
            args=["--start-maximized", "--disable-blink-features=AutomationControlled"]
        )
        ctx = await browser.new_context(
            viewport=None,
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/124.0.0.0 Safari/537.36"
            ),
        )
        page = await ctx.new_page()
        await page.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")

        log_cb("inf", "Navigating to Google — solve any CAPTCHA in the browser window...")
        status_cb("🔐 Browser is open — solve CAPTCHA if prompted, then wait...")

        await page.goto("https://www.google.com/search?q=instagram", wait_until="domcontentloaded", timeout=20000)

        for tick in range(36):  # wait up to 3 min
            await page.wait_for_timeout(5000)
            content = await page.content()
            if "unusual traffic" not in content.lower() and "captcha" not in content.lower():
                log_cb("ok", f"CAPTCHA cleared after {(tick+1)*5}s ✅")
                break
            else:
                log_cb("warn", f"Still on CAPTCHA... ({(tick+1)*5}s) — solve it in the browser window")

        cookies = await ctx.cookies()
        with open(SESSION_FILE, "w") as f:
            json.dump(cookies, f)

        log_cb("ok", f"Saved {len(cookies)} cookies → {SESSION_FILE}")
        status_cb("✅ Session saved! Close the browser and start hunting.")

        await page.wait_for_timeout(8000)
        await browser.close()

# ── Core scraper ──────────────────────────────────────────────────────────────
async def scrape_leads(niches, cities, leads_per_city, log_cb, progress_cb):
    results      = []
    seen_handles = set()

    queries = [
        {"city": city, "niche": niche,
         "query": f'site:instagram.com "{niche}" "{city}"'}
        for city  in cities
        for niche in niches
    ]
    total   = len(queries)
    target  = leads_per_city * len(cities)

    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            args=["--disable-blink-features=AutomationControlled",
                  "--no-sandbox", "--disable-dev-shm-usage"]
        )
        ctx = await browser.new_context(
            viewport={"width": 1366, "height": 768},
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/124.0.0.0 Safari/537.36"
            ),
        )

        # Load saved session
        if session_exists():
            try:
                cookies = json.load(open(SESSION_FILE))
                await ctx.add_cookies(cookies)
                log_cb("ok", f"Session loaded ({len(cookies)} cookies)")
            except Exception as e:
                log_cb("err", f"Session load failed: {e}")
        else:
            log_cb("warn", "No session — CAPTCHA risk HIGH. Verify session first!")

        page = await ctx.new_page()
        await page.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")

        captcha_hit = False

        # ── Phase 1: Google search for handles ──
        for qi, search in enumerate(queries):
            if len(results) >= target or captcha_hit:
                break

            log_cb("inf", f"[{qi+1}/{total}] Searching: {search['niche']} in {search['city']}")
            progress_cb((qi + 1) / total * 0.45)

            for pg in range(3):
                if len(results) >= target or captcha_hit:
                    break
                try:
                    url = ("https://www.google.com/search?q="
                           + search["query"].replace(" ", "+")
                           + f"&start={pg * 10}")
                    await page.goto(url, wait_until="domcontentloaded", timeout=15000)
                    await page.wait_for_timeout(1600 + pg * 300)

                    html = await page.content()
                    if "captcha" in html.lower() or "unusual traffic" in html.lower():
                        log_cb("err", "⚠ CAPTCHA hit — re-verify session!")
                        captcha_hit = True
                        break

                    links = await page.locator('a[href*="instagram.com"]').all()
                    for link in links:
                        try:
                            href   = await link.get_attribute("href") or ""
                            handle = parse_ig_handle(href)
                            if not handle or handle in seen_handles:
                                continue
                            seen_handles.add(handle)

                            snippet = ""
                            try:
                                snippet = await link.locator("xpath=../..").inner_text(timeout=600)
                            except:
                                pass

                            results.append({
                                "city":        search["city"],
                                "niche":       search["niche"],
                                "handle":      f"@{handle}",
                                "ig_url":      f"https://instagram.com/{handle}",
                                "bio":         "",
                                "email":       extract_email(snippet),
                                "phone":       extract_phone(snippet),
                                "website":     "",
                                "has_website": False,
                            })
                            log_cb("ok", f"  Found @{handle} ({search['city']})")
                        except:
                            continue

                    await page.wait_for_timeout(900)

                except Exception as e:
                    log_cb("err", f"  Search error: {str(e)[:70]}")

        # ── Phase 2: Enrich each profile ──
        if results and not captcha_hit:
            log_cb("inf", f"Enriching {len(results)} profiles — checking for websites...")
            for i, r in enumerate(results):
                progress_cb(min(1.0, 0.45 + (i + 1) / len(results) * 0.55))
                try:
                    await page.goto(r["ig_url"], wait_until="domcontentloaded", timeout=12000)
                    await page.wait_for_timeout(1200)

                    bio = ""
                    try:
                        bio = await page.locator('meta[name="description"]').get_attribute("content") or ""
                    except:
                        pass

                    # Check for external website link
                    website = ""
                    has_web = False
                    try:
                        el = page.locator('a[href*="l.instagram.com"]').first
                        if await el.count() > 0:
                            website = await el.get_attribute("href") or ""
                            has_web = bool(website)
                    except:
                        pass

                    # Also check bio text for URLs
                    if not has_web:
                        url_in_bio = re.search(r'https?://\S+|www\.\S+', bio)
                        if url_in_bio:
                            has_web = True
                            website = url_in_bio.group(0)

                    if not r["email"]:
                        r["email"] = extract_email(bio)
                    if not r["phone"]:
                        r["phone"] = extract_phone(bio)

                    r["bio"]         = bio[:260].replace("\n", " ").strip()
                    r["website"]     = website
                    r["has_website"] = has_web

                    icon = "⚠ has website" if has_web else "✅ NO website"
                    log_cb("inf" if has_web else "ok", f"  {icon} — @{r['handle']}")

                except Exception as e:
                    log_cb("err", f"  Could not enrich @{r['handle']}: {str(e)[:50]}")

                await page.wait_for_timeout(500)

        # Save refreshed cookies
        try:
            cookies = await ctx.cookies()
            with open(SESSION_FILE, "w") as f:
                json.dump(cookies, f)
            log_cb("inf", "Session refreshed & saved.")
        except:
            pass

        await browser.close()

    return results


# ── UI ─────────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
    <h1>LEADHUNTER</h1>
    <div class="sub">find instagram profiles with no website → your perfect outreach targets</div>
</div>
""", unsafe_allow_html=True)

col_l, col_r = st.columns([1, 1.7], gap="large")

with col_l:
    st.markdown('<div class="tag">00 — Session</div>', unsafe_allow_html=True)
    if session_exists():
        mtime = datetime.fromtimestamp(os.path.getmtime(SESSION_FILE)).strftime("%d %b %Y %H:%M")
        st.markdown(f'<div class="badge b-ok">✅ Session active — saved {mtime}</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="badge b-warn">⚠ No session — verify before hunting</div>', unsafe_allow_html=True)

    verify_btn = st.button("🔐 Verify Session (solve CAPTCHA)", key="verify")

    st.markdown("---")

    st.markdown('<div class="tag">01 — Niche Keywords</div>', unsafe_allow_html=True)
    niche_input = st.text_input(
        "keywords",
        placeholder="e.g. fitness coach, nutritionist, yoga studio",
        label_visibility="collapsed"
    )

    st.markdown('<div class="tag" style="margin-top:1rem">02 — Location</div>', unsafe_allow_html=True)
    country = st.selectbox("Country", list(COUNTRIES.keys()), label_visibility="collapsed")
    cities  = st.multiselect(
        "Cities",
        list(COUNTRIES[country].keys()),
        default=list(COUNTRIES[country].keys())[:2],
        label_visibility="collapsed"
    )

    st.markdown('<div class="tag" style="margin-top:1rem">03 — Volume</div>', unsafe_allow_html=True)
    leads_per_city = st.slider("Leads per city", 10, 150, 50, step=10, label_visibility="collapsed")
    total_target = leads_per_city * len(cities) if cities else 0
    st.markdown(
        f'<div style="font-size:0.68rem;color:#3a4a5c;margin-bottom:0.5rem">'
        f'target → <span style="color:#00f5a0">{total_target} leads</span> '
        f'across <span style="color:#00d9f5">{len(cities)} cities</span></div>',
        unsafe_allow_html=True
    )

    run_btn = st.button("🚀 Start Hunting", key="run")

with col_r:
    st.markdown('<div class="tag">Live Output</div>', unsafe_allow_html=True)

    ph_status   = st.empty()
    ph_progress = st.empty()
    ph_log      = st.empty()
    ph_results  = st.empty()

    if not run_btn and not verify_btn:
        ph_status.markdown("""
        <div style="text-align:center;padding:5rem 1rem">
            <div style="font-size:2.5rem">🎯</div>
            <div style="font-size:0.68rem;color:#1a2535;margin-top:1.25rem;line-height:2.2">
                → step 1: verify session (avoids CAPTCHA)<br>
                → step 2: enter niche + pick cities<br>
                → step 3: hit Start Hunting<br>
                → step 4: download no-website leads CSV
            </div>
        </div>
        """, unsafe_allow_html=True)


# ── Verify flow ────────────────────────────────────────────────────────────────
if verify_btn:
    logs = []

    def vlog(kind, msg):
        ts = datetime.now().strftime("%H:%M:%S")
        logs.append(f'<span class="{kind}">[{ts}] {msg}</span>')
        ph_log.markdown(
            f'<div class="logbox">{"<br>".join(logs[-15:])}</div>',
            unsafe_allow_html=True
        )

    def vstatus(msg):
        ph_status.markdown(
            f'<p style="font-size:0.78rem;color:#f5a700;margin-bottom:0.75rem">{msg}</p>',
            unsafe_allow_html=True
        )

    vstatus("⏳ Launching browser window...")
    asyncio.run(run_verify_session(vlog, vstatus))
    ph_status.markdown(
        '<p style="font-size:0.78rem;color:#00f5a0">✅ Session saved — ready to hunt!</p>',
        unsafe_allow_html=True
    )
    st.rerun()


# ── Scrape flow ────────────────────────────────────────────────────────────────
if run_btn:
    niches = [n.strip() for n in niche_input.split(",") if n.strip()] if niche_input else []

    if not niches:
        st.error("⚠️ Enter at least one niche keyword!")
    elif not cities:
        st.error("⚠️ Select at least one city!")
    else:
        logs = []

        def log_cb(kind, msg):
            ts = datetime.now().strftime("%H:%M:%S")
            logs.append(f'<span class="{kind}">[{ts}] {msg}</span>')
            ph_log.markdown(
                f'<div class="logbox">{"<br>".join(logs[-14:])}</div>',
                unsafe_allow_html=True
            )

        def progress_cb(val):
            ph_progress.progress(min(val, 1.0))

        if not session_exists():
            ph_status.markdown(
                '<p style="font-size:0.78rem;color:#f5a700">⚠ No session — CAPTCHA may block results. Verify first!</p>',
                unsafe_allow_html=True
            )

        ph_status.markdown(
            '<p style="font-size:0.78rem;color:#00d9f5">⚡ Scraping in progress…</p>',
            unsafe_allow_html=True
        )

        results    = asyncio.run(scrape_leads(niches, cities, leads_per_city, log_cb, progress_cb))
        no_website = [r for r in results if not r["has_website"]]

        # Metrics
        ph_results.markdown(f"""
        <div class="metrics">
            <div class="m-card">
                <div class="num">{len(results)}</div>
                <div class="lbl">Profiles Found</div>
            </div>
            <div class="m-card">
                <div class="num" style="color:#00f5a0">{len(no_website)}</div>
                <div class="lbl">No Website ✅</div>
            </div>
            <div class="m-card">
                <div class="num" style="color:#00d9f5">{sum(1 for r in results if r['email'])}</div>
                <div class="lbl">Emails Found</div>
            </div>
            <div class="m-card">
                <div class="num" style="color:#f5a700">{sum(1 for r in results if r['phone'])}</div>
                <div class="lbl">Phones Found</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        ph_status.markdown(
            f'<p style="font-size:0.78rem;color:#00f5a0">✅ Done — {len(no_website)} no-website leads ready for outreach</p>',
            unsafe_allow_html=True
        )

        if results:
            df      = pd.DataFrame(results)
            df_show = df[~df["has_website"]].drop(columns=["has_website"])

            st.dataframe(df_show, use_container_width=True, height=300)

            csv   = df_show.to_csv(index=False).encode("utf-8")
            fname = f"leads_nowebsite_{datetime.now().strftime('%Y%m%d_%H%M')}.csv"
            st.download_button("⬇️ Download No-Website Leads CSV", csv, fname, "text/csv")
        else:
            st.warning("No leads found. Try different keywords or re-verify your session.")