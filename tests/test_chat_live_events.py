import asyncio
import threading

from app.chat_live_events import publish, publish_read, subscribe, unsubscribe


def test_chat_live_events_are_account_scoped_and_cross_thread():
    async def run():
        first = subscribe("account-a")
        second = subscribe("account-b")
        try:
            sender = threading.Thread(target=publish, args=("account-a", "chat-1"))
            sender.start()
            sender.join()
            assert await asyncio.wait_for(first[1].get(), 1) == {
                "event": "message", "cid": "chat-1"
            }
            publish_read("account-a", "chat-1", "message.PNM")
            assert await asyncio.wait_for(first[1].get(), 1) == {
                "event": "read", "cid": "chat-1", "messageId": "message.PNM"
            }
            assert second[1].empty()
        finally:
            unsubscribe("account-a", first)
            unsubscribe("account-b", second)

    asyncio.run(run())
