import aiohttp
import asyncio
import urllib.parse

# ===== CONFIG =====
USER_TOKEN = ""

# ล็อคเฉพาะ 1 คน
ALLOWED_USER_IDS = {"1410204530901258251"}  # ใส่ ID คนที่ต้องการ

# ล็อคเฉพาะ 1 channel
LOCKED_CHANNEL_ID = "1261661002911584316"  # ใส่ ID channel

# อิโมจิ
ALLOWED_EMOJI = "🫶"  # สำหรับผู้ใช้ที่อนุญาต
BLOCKED_EMOJI = "💀"  # สำหรับผู้ใช้ที่ไม่ได้อนุญาต

HEADERS = {
    "Authorization": USER_TOKEN,
    "Content-Type": "application/json"
}

# ===== FUNCTIONS =====
async def add_reaction(session, channel_id, message_id, emoji):
    """ใส่อิโมจิ reaction ให้ message"""
    # ต้อง encode emoji ให้เป็น URL safe
    emoji_encoded = urllib.parse.quote(emoji)
    url = f"https://discord.com/api/v10/channels/{channel_id}/messages/{message_id}/reactions/{emoji_encoded}/@me"
    async with session.put(url, headers=HEADERS) as resp:
        if resp.status in (200, 204):
            print(f"🎯 Added reaction {emoji} to message {message_id}")
        else:
            print(f"❌ Failed to add reaction {emoji} to message {message_id}: {resp.status}")

async def check_messages(session):
    """ตรวจสอบ messages และใส่อิโมจิ reaction"""
    url = f"https://discord.com/api/v10/channels/{LOCKED_CHANNEL_ID}/messages?limit=10"
    async with session.get(url, headers=HEADERS) as resp:
        if resp.status != 200:
            print(f"❌ Failed to fetch messages: {resp.status}")
            return
        messages = await resp.json()

    for msg in messages:
        author_id = msg.get("author", {}).get("id")
        message_id = msg.get("id")
        if author_id in ALLOWED_USER_IDS:
            await add_reaction(session, LOCKED_CHANNEL_ID, message_id, ALLOWED_EMOJI)
        else:
            await add_reaction(session, LOCKED_CHANNEL_ID, message_id, BLOCKED_EMOJI)

# ===== MAIN =====
async def main():
    async with aiohttp.ClientSession() as session:
        while True:
            await check_messages(session)
            await asyncio.sleep(1)  # ตรวจสอบทุก 1 วินาที

# ===== RUN =====
if __name__ == "__main__":
    asyncio.run(main())
