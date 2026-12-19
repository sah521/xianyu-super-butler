import asyncio

from app.reply_server import _AccountRequestDedup


def test_live_refresh_bypasses_short_conversation_cache():
    async def check():
        cache = _AccountRequestDedup()
        calls = 0

        async def fetch():
            nonlocal calls
            calls += 1
            return {"redPoint": calls}

        assert (await cache.run("conversations|account|None|30", fetch))["redPoint"] == 1
        assert (await cache.run("conversations|account|None|30", fetch))["redPoint"] == 1
        assert (await cache.run("conversations|account|None|30", fetch, fresh=True))["redPoint"] == 2

    asyncio.run(check())
