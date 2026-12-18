"""Capture key UI pages of the Laravel backend as PNGs into docs/img/.

Usage: python scripts/capture_screenshots.py  (server already running on :8085)
"""
import os
from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8085"
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs", "img")
os.makedirs(OUT, exist_ok=True)

ADMIN_EMAIL = os.environ.get("ADMIN_EMAIL", "admin@example.com")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "password")

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=2)

    def shot(url, name, full=False):
        page.goto(url, wait_until="networkidle")
        page.wait_for_timeout(400)
        path = os.path.join(OUT, name)
        page.screenshot(path=path, full_page=full)
        print("saved", path, page.title())

    shot(BASE + "/", "01-home.png")
    shot(BASE + "/login", "02-login.png")

    # Log in with seeded admin (session auth via /api/auth/session-login)
    page.goto(BASE + "/login", wait_until="networkidle")
    page.fill("#email", ADMIN_EMAIL)
    page.fill("#password", ADMIN_PASSWORD)
    page.click('button[type=submit]')
    page.wait_for_url(BASE + "/dashboard", timeout=15000)
    print("logged in as", ADMIN_EMAIL)

    shot(BASE + "/admin/dashboard", "03-admin-dashboard.png", full=True)
    shot(BASE + "/admin/categories", "04-admin-categories.png", full=True)
    shot(BASE + "/admin/orders", "05-admin-orders.png", full=True)
    browser.close()
print("done")
