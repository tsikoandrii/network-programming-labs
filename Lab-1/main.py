import os
import asyncio
from dotenv import load_dotenv
from telethon import TelegramClient

load_dotenv()

API_ID = os.getenv("API_ID", "<api_id>")
API_HASH = os.getenv("API_HASH", "<api_hash>")

async def main():

    try:
        group_id = int(input("Введи ID групи: ").strip())
    except ValueError:
        print("Введи числовий ID групи, наприклад -1001234567890.")
        return

    async with TelegramClient("anon", API_ID, API_HASH) as client:
        await client.get_dialogs()
        chat = await client.get_entity(group_id)

        async for user in client.iter_participants(chat, limit=10):
            name = user.first_name or ""
            username = f"@{user.username}" if user.username else ""
            print(user.id, name, username)

            if user.username:
                await client.send_message(chat, f"@{user.username}, Hi)")


if __name__ == "__main__":
    asyncio.run(main())