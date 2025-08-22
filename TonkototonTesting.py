# digistudy_async.py
import os
import asyncio
from playwright.async_api import async_playwright, expect, Page

START_URL = "https://digistudy.sing.jp/auth/student?user_key=$2y$10$EARNU4SwVoZqcBbl3sHzA./PFceK04lyF.vcC1gQQjFmFAhjX1.pS"
PASSWORD = os.getenv("DIGISTUDY_PW", "Aa12")

async def click_if_visible(page: Page, selector: str, *, has_text_regex: str | None = None):
    """Click nếu element nhìn thấy; bỏ qua nếu không có."""
    try:
        handle = page.locator(selector) if not has_text_regex else page.get_by_role("button").filter(has_text=has_text_regex)
        if await handle.is_visible():
            await handle.click()
    except Exception:
        pass

async def run_flow(page: Page):
    # Đăng nhập
    await page.goto(START_URL, wait_until="domcontentloaded")
    pw = page.get_by_role("textbox", name="パスワード")
    await expect(pw).to_be_visible()
    await pw.fill(PASSWORD)
    await pw.press("Enter")

    # Vào 国語
    await page.wait_for_load_state("load")
    kokugo = page.get_by_role("img", name="国語")
    await kokugo.wait_for(state="visible", timeout=15000)
    await kokugo.click()

    # --------- CÂU 1 ---------
    await page.wait_for_load_state("load")
    # Cách 1: rõ ràng với tiền tố
    await page.locator('xpath=//*[@id="1-0"]').click()
    await page.locator('xpath=//*[@id="1047324"]').click()
    await page.get_by_role("button", name="こたえあわせ").click()
    span_first = page.get_by_text('ねる', exact=True).first
    if await span_first.is_visible():
        print("✅ 1番のこたえ表示されること")
    else:
        print("❌ 1番のこたえひょうじされないこと")
    await page.get_by_role("button", name="つぎへ").click()

    # --------- CÂU 2 ---------
    await page.locator('xpath=//*[@id="1047328"]').click()
    await page.get_by_role("button", name="こたえあわせ").click()
    span_first = page.get_by_text('ねる', exact=True).first
    if await span_first.is_visible():
        print("✅ 2番のこたえ表示されること")
    else:
        print("❌ 2番のこたえひょうじされないこと")
    await page.get_by_role("button", name="つぎへ").click()

    # --------- CÂU 3 ---------
    await page.locator('xpath=//*[@id="1047329"]').click()
    await page.get_by_role("button", name="こたえあわせ").click()
    span_first = page.get_by_text('わらう', exact=True).first
    if await span_first.is_visible():
        print("✅ 3番のこたえ表示されること")
    else:
        print("❌ 3番のこたえひょうじされないこと")
    await page.get_by_role("button", name="つぎへ").click()

    # --------- CÂU 4 ---------
    await page.locator('xpath=//*[@id="1047332"]').click()
    await page.locator('xpath=//*[@id="1047333"]').click()
    await page.get_by_role("button", name="こたえあわせ").click()
    span_first = page.get_by_text('あめが　ふる', exact=True).first
    if await span_first.is_visible():
        print("✅ 4番のこたえ表示されること")
    else:
        print("❌ 4番のこたえひょうじされないこと")
    await page.get_by_role("button", name="つぎへ").click()

    # --------- CÂU 5 + kết thúc ---------
    await page.locator('xpath=//*[@id="1047337"]').click()
    await page.locator('xpath=//*[@id="1047336"]').click()
    await page.get_by_role("button", name="こたえあわせ").click()
    span_first = page.get_by_text('とり', exact=True).first
    if await span_first.is_visible():
        print("✅ 5番のこたえ表示されること")
    else:
        print("❌ 5番のこたえひょうじされないこと")
    await page.get_by_role("button", name="ふりかえり").click()
    await page.get_by_role("button", name="おわる").click()

    # (Tuỳ app) Có thể kiểm tra URL/element xác nhận hoàn tất
    # await expect(page).to_have_url(re.compile("some/finish/path"))

async def main():
    async with async_playwright() as p:
        # Mở Chrome stable. Nếu không có Chrome, bỏ channel="chrome" để dùng Chromium.
        browser = await p.chromium.launch(channel="chrome", headless=False)
        context = await browser.new_context()
        page = await context.new_page()

        # (Tuỳ chọn) Bật tracing để debug nếu fail
        # await context.tracing.start(screenshots=True, snapshots=True, sources=True)

        try:
            await run_flow(page)
        finally:
            # await context.tracing.stop(path="trace.zip")
            # Không tự đóng để bạn xem kết quả; bật hai dòng dưới nếu muốn đóng tự động
            # await context.close()
            # await browser.close()
            pass

if __name__ == "__main__":
    # Tăng timeout toàn cục nếu mạng chậm
    asyncio.run(main())
