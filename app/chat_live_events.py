"""Account-scoped hints for the management chat page.

The hint contains no message body. The browser fetches the authoritative
conversation and message pages after receiving it.
"""

import asyncio
from collections import defaultdict
from threading import Lock


_subscribers = defaultdict(set)
_lock = Lock()


def subscribe(account_id: str):
    loop = asyncio.get_running_loop()
    queue = asyncio.Queue(maxsize=1)
    subscriber = (loop, queue)
    with _lock:
        _subscribers[account_id].add(subscriber)
    return subscriber


def unsubscribe(account_id: str, subscriber):
    with _lock:
        members = _subscribers.get(account_id)
        if members is not None:
            members.discard(subscriber)
            if not members:
                _subscribers.pop(account_id, None)


def publish(account_id: str, cid: str):
    _publish(account_id, {"event": "message", "cid": cid})


def publish_read(account_id: str, cid: str, message_id: str):
    _publish(account_id, {"event": "read", "cid": cid, "messageId": message_id})


def _publish(account_id: str, event: dict):
    with _lock:
        members = tuple(_subscribers.get(account_id, ()))
    for loop, queue in members:
        def enqueue(target=queue):
            if target.full():
                target.get_nowait()
            target.put_nowait(event)

        if not loop.is_closed():
            try:
                loop.call_soon_threadsafe(enqueue)
            except RuntimeError:
                pass
