
import os
import time
import requests

TOKEN = os.environ.get("RUBIKA_TOKEN")

if not TOKEN:
    raise RuntimeError("Rubika token is not configured")

BASE = f"https://botapi.rubika.ir/v3/{TOKEN}"

def api(method, data=None):
    response = requests.post(
        f"{BASE}/{method}",
        json=data or {},
        timeout=30
    )
    response.raise_for_status()
    result = response.json()
    if result.get("status") != "OK":
        raise RuntimeError(str(result))
    return result.get("data", {})

def send(chat_id, text):
    return api("sendMessage", {
        "chat_id": chat_id,
        "text": text
    })

def handle(update):
    message = update.get("new_message") or {}
    chat_id = update.get("chat_id")
    text = message.get("text", "").strip()

    if not chat_id or not text:
        return

    if text in ["/start", "شروع"]:
        send(chat_id,
             "سلام! به ربات قیمت روز بازار خوش آمدید ❤️\n"
             "ارز، طلا، نقره و سکه\n\n"
             "برای دریافت قیمت‌ها، از گزینه‌های زیر استفاده کنید.")
    elif text in ["قیمت به‌روز", "قیمت لحظه‌ای"]:
        send(chat_id, "در حال آماده‌سازی سرویس قیمت به‌روز هستیم.")
    elif text == "قیمت ارز":
        send(chat_id, "بخش قیمت ارز به‌زودی فعال می‌شود.")
    elif text == "قیمت طلا و سکه":
        send(chat_id, "بخش قیمت طلا و سکه به‌زودی فعال می‌شود.")
    elif text == "قیمت نقره":
        send(chat_id, "بخش قیمت نقره به‌زودی فعال می‌شود.")
    else:
        send(chat_id, "پیام شما دریافت شد. به‌زودی پاسخ داده می‌شود.")

def main():
    offset = None
    while True:
        try:
            payload = {"limit": 20}
            if offset:
                payload["offset_id"] = offset

            result = api("getUpdates", payload)

            for update in result.get("updates", []):
                try:
                    handle(update)
                except Exception as error:
                    print("Update error:", error)

            offset = result.get("next_offset_id", offset)

        except Exception as error:
            print("Connection error:", error)
            time.sleep(5)

if __name__ == "__main__":
    main()
