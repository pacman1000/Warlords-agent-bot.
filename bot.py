"""
Warlords Agent Bot – main entry point.

Supports both Guild Install (type 0) and User Install (type 1) installation
contexts as described in the Discord Application Integration Types docs.
"""

from __future__ import annotations

import logging
import os

import discord
from discord import app_commands
from dotenv import load_dotenv

load_dotenv()

log = logging.getLogger(__name__)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)


# ---------------------------------------------------------------------------
# Bot setup
# ---------------------------------------------------------------------------
class WarlordsBot(discord.Client):
    """Discord client for Warlords Agent Bot."""

    def __init__(self) -> None:
        intents = discord.Intents.default()
        super().__init__(intents=intents, application_id=_application_id())
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self) -> None:
        test_guild_id = os.getenv("TEST_GUILD_ID", "").strip()
        if test_guild_id:
            guild = discord.Object(id=int(test_guild_id))
            self.tree.copy_global_to(guild=guild)
            await self.tree.sync(guild=guild)
            log.info("Commands synced to test guild %s", test_guild_id)
        else:
            await self.tree.sync()
            log.info("Commands synced globally")

    async def on_ready(self) -> None:
        log.info("Logged in as %s (ID: %s)", self.user, self.user.id)


def _application_id() -> int | None:
    raw = os.getenv("APPLICATION_ID", "").strip()
    return int(raw) if raw else None


bot = WarlordsBot()

# ---------------------------------------------------------------------------
# Application commands
#
# Each command is decorated with:
#   @app_commands.allowed_installs(guilds=True, users=True)
#       → available as GUILD_INSTALL (type 0) and USER_INSTALL (type 1)
#   @app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
#       → usable in server channels, bot DMs, and GDMs/private channels
# ---------------------------------------------------------------------------


@bot.tree.command(name="ping", description="Check if the bot is online.")
@app_commands.allowed_installs(guilds=True, users=True)
@app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
async def ping(interaction: discord.Interaction) -> None:
    """Responds with the current WebSocket latency."""
    latency_ms = round(bot.latency * 1000)
    await interaction.response.send_message(
        f"🏓 Pong! Latency: **{latency_ms} ms**", ephemeral=True
    )


@bot.tree.command(name="info", description="Show information about the bot.")
@app_commands.allowed_installs(guilds=True, users=True)
@app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
async def info(interaction: discord.Interaction) -> None:
    """Displays bot info including supported installation contexts."""
    embed = discord.Embed(
        title="Warlords Agent Bot",
        description=(
            "A Discord bot that supports both **Guild Install** and "
            "**User Install** installation contexts."
        ),
        color=discord.Color.blurple(),
    )
    embed.add_field(
        name="Installation Contexts",
        value=(
            "• `GUILD_INSTALL` (type 0) – installable to servers\n"
            "• `USER_INSTALL` (type 1) – installable to users"
        ),
        inline=False,
    )
    embed.add_field(
        name="Scopes (Guild)",
        value="`applications.commands`, `bot`",
        inline=True,
    )
    embed.add_field(
        name="Scopes (User)",
        value="`applications.commands`",
        inline=True,
    )
    embed.set_footer(text=f"App ID: {bot.application_id}")
    await interaction.response.send_message(embed=embed, ephemeral=True)


@bot.tree.command(name="install_info", description="Show how to install this bot.")
@app_commands.allowed_installs(guilds=True, users=True)
@app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
async def install_info(interaction: discord.Interaction) -> None:
    """Explains guild vs user installation contexts."""
    embed = discord.Embed(
        title="How to Install Warlords Agent Bot",
        color=discord.Color.green(),
    )
    embed.add_field(
        name="Server Install (Guild)",
        value=(
            "Add the bot to a server with the `bot` + `applications.commands` "
            "scopes. Requires **Manage Server** permission in that server.\n"
            "Permissions granted: `2048` (Send Messages)."
        ),
        inline=False,
    )
    embed.add_field(
        name="User Install",
        value=(
            "Install the bot directly to your account with the "
            "`applications.commands` scope. The bot is then accessible "
            "across all your servers, DMs, and GDMs."
        ),
        inline=False,
    )
    await interaction.response.send_message(embed=embed, ephemeral=True)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------


def main() -> None:
    token = os.getenv("DISCORD_TOKEN", "").strip()
    if not token:
        raise RuntimeError(
            "DISCORD_TOKEN environment variable is not set. "
            "Copy .env.example to .env and fill in your bot token."
        )
    bot.run(token, log_handler=None)


if __name__ == "__main__":
    main()
