import unittest
from types import SimpleNamespace

import discord

from lightning.cogs.automod.cog import AutoMod
from lightning.cogs.mod.cog import Mod


class FakeResponse:
    status = 400
    reason = "Bad Request"


class FakeMember:
    def __init__(self, display_name):
        self.name = "member"
        self.display_name = display_name
        self.nick = None
        self.edits = []

    async def edit(self, *, nick, reason):
        self.edits.append(nick)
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
        self.assertEqual(member.nick, "tm)(tm)(tm)(tm)(tm)(tm)(tm)(tm)(")

    async def test_auto_normalize_caps_nickname_without_auto_dehoist(self):
        automod = object.__new__(AutoMod)
        cog = object.__new__(Mod)
        cog.format_reason = lambda *args, **kwargs: "Auto normalize test"
        moderator = SimpleNamespace(name="mod", display_name="mod", id=1, mention="<@1>")
        automod.bot = SimpleNamespace(get_cog=lambda name: cog, user=moderator)
        member = FakeMember("\u2122" * 20)
        record = SimpleNamespace(auto_normalize=True, auto_dehoist=False)

        await automod.handle_name_changing(member, record)

        self.assertEqual(member.edits, ["(tm)(tm)(tm)(tm)(tm)(tm)(tm)(tm)",
                                        "tm)(tm)(tm)(tm)(tm)(tm)(tm)(tm)("])
