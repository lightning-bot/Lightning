import unittest
from types import SimpleNamespace

import discord

from lightning.cogs.mod.cog import Mod


class FakeResponse:
    status = 400
    reason = "Bad Request"


class FakeMember:
    def __init__(self, display_name):
        self.name = "member"
        self.display_name = display_name
        self.nick = None

    async def edit(self, *, nick, reason):
        if nick is not None and (len(nick) < 1 or len(nick) > 32):
            raise discord.HTTPException(
                FakeResponse(),
                {"code": 50035, "message": "Invalid Form Body"},
            )
        self.nick = nick


class TestSanitizeMember(unittest.IsolatedAsyncioTestCase):
    async def test_sanitize_member_truncates_unidecoded_nick(self):
        cog = object.__new__(Mod)
        cog.format_reason = lambda *args, **kwargs: "Sanitization done by test"
        member = FakeMember("\u2122" * 20)
        moderator = SimpleNamespace(name="mod", display_name="mod", id=1, mention="<@1>")

        changed = await cog.sanitize_member(member, moderator)

        self.assertTrue(changed)
        self.assertIsNotNone(member.nick)
        self.assertLessEqual(len(member.nick), 32)
        self.assertTrue(member.nick.startswith("tm"))
