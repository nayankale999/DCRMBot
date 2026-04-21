import re
from playwright.sync_api import Playwright, sync_playwright, expect


def run(playwright: Playwright) -> None:
    browser = playwright.chromium.launch(headless=False)
    context = browser.new_context()
    page = context.new_page()
    page.goto("https://login.microsoftonline.com/ac2b8ca8-067c-4035-8060-5e9e3ef79a45/oauth2/authorize?client_id=00000007-0000-0000-c000-000000000000&response_type=code%20id_token&scope=openid%20profile&state=OpenIdConnect.AuthenticationProperties%3DMAAAAJXtLV8F3BHxjHoAIkgafCXjjqHR5Oz9ntJYZBRQItgnyLdDfCq41GXfgHBMp_aPcQEAAAABAAAACS5yZWRpcmVjdLQBaHR0cHM6Ly9ib3dtZW4uY3JtMTEuZHluYW1pY3MuY29tL21haW4uYXNweD9hcHBpZD01OTIyNmVkMi1hMzQzLWViMTEtYmIyMy0wMDBkM2E3ZmNlYTkmcGFnZXR5cGU9ZW50aXR5bGlzdCZldG49b3Bwb3J0dW5pdHkmdmlld2lkPTAwMDAwMDAwLTAwMDAtMDAwMC0wMGFhLTAwMDAxMDAwMzAwMCZ2aWV3VHlwZT0xMDM5%26ReplyUrl%3DMAAAAJXtLV8F3BHxjHoAIkgafCUgeUbcZYGyjLM4xrCsOz0FRWNfZBR6t8REe5SxmGInf2h0dHBzOi8vY3dsLS1nYnJjcm1saXZlc2c2MDEuY3JtMTEuZHluYW1pY3MuY29tLw%253d%253d%26RedirectTo%3DMAAAAJXtLV8F3BHxjHoAIkgafCVmZxWXRouhGxIfWbG9jXazcH54X47EWm32aXs0FDSgpmh0dHBzOi8vYm93bWVuLmNybTExLmR5bmFtaWNzLmNvbS8%253d%26RedirectToForMcas%3Dhttps%253a%252f%252fbowmen.crm11.dynamics.com%252fmain.aspx%253fappid%253d59226ed2-a343-eb11-bb23-000d3a7fcea9%2526pagetype%253dentitylist%2526etn%253dopportunity%2526viewid%253d00000000-0000-0000-00aa-000010003000%2526viewType%253d1039&response_mode=form_post&nonce=639067176162501185.OTFiNWY5OTUtMDExNi00ZjYyLTkwMTMtMmQ2NWI1NTJhYTFhNTY1NzRkNDMtYjExYy00YTUzLWFlNjUtOGM3ZTZmMTdkYWIw&redirect_uri=https%3A%2F%2Fcwl--gbrcrmlivesg601.crm11.dynamics.com%2F&max_age=86400&claims=%7B%22id_token%22%3A%7B%22xms_cc%22%3A%7B%22values%22%3A%5B%22CP1%22%5D%7D%7D%7D&x-client-SKU=ID_NET472&x-client-ver=8.14.0.0&sso_reload=true")
    page.get_by_role("textbox", name="Enter your email, phone, or").click()
    page.get_by_role("textbox", name="Enter your email, phone, or").fill("nkale@bowmengroup.com")
    page.get_by_role("textbox", name="Enter your email, phone, or").press("Enter")
    page.get_by_role("button", name="Next").click()
    page.get_by_role("textbox", name="Enter the password for nkale@").click()
    page.get_by_role("textbox", name="Enter the password for nkale@").fill("BGL2024Aug")
    page.get_by_role("button", name="Sign in").click()
    page.get_by_role("button", name="Yes").click()
    page.goto("https://bowmen.crm11.dynamics.com/main.aspx?appid=59226ed2-a343-eb11-bb23-000d3a7fcea9&pagetype=entitylist&etn=opportunity&viewid=00000000-0000-0000-00aa-000010003000&viewType=1039")
    page.get_by_role("link", name="migration project").first.click()
    page.get_by_role("menuitem", name="Close as Lost").click()
    page.get_by_role("textbox", name="Description").click()
    page.get_by_role("textbox", name="Description").fill("no response")
    page.get_by_role("button", name="OK").click()
    page.get_by_role("button", name="OK").click()
    page.close()

    # ---------------------
    context.close()
    browser.close()


with sync_playwright() as playwright:
    run(playwright)
