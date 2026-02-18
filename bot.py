import discord
from discord import app_commands
import json
import os
import datetime
from dotenv import load_dotenv

load_dotenv()

def _parse_bool_env(name: str, default: bool = False) -> bool:
    val = os.getenv(name)
    if val is None:
        return default
    return val.strip().lower() in {"1", "true", "yes", "y", "on"}

intents = discord.Intents.default()
intents.guilds = True
# `on_member_join` requires the Server Members Intent both in code AND enabled in the Developer Portal.
# Keep it off by default so the bot can still run without privileged intents.
intents.members = _parse_bool_env("ENABLE_MEMBERS_INTENT", default=False)
bot = discord.Client(intents=intents)
tree = app_commands.CommandTree(bot)

# ─── REPLACE CHANNEL ID BELOW ────────────────
PRAT_USER_ID   = 1357987963878903898
KAZAMI_USER_ID = 941869945967480842
TAKE_THE_BLACK = 1359939554529775727
# ─────────────────────────────────────────────

@bot.event
async def on_ready():
    await tree.sync()
    # Avoid UnicodeEncodeError on some Windows console codepages.
    print(f"Online as {bot.user}")
    if not intents.members:
        print(
            "Note: member-join welcomes are disabled because ENABLE_MEMBERS_INTENT is off. "
            "To enable: set ENABLE_MEMBERS_INTENT=1 and enable 'Server Members Intent' in the Developer Portal."
        )

@bot.event
async def on_member_join(member):
    if not intents.members:
        return
    try:
        with open("config.json") as f:
            config = json.load(f)
    except:
        return

    channel_id = config.get(str(member.guild.id))
    if not channel_id:
        return

    channel = bot.get_channel(int(channel_id))

    embed = discord.Embed(
        title="THE NIGHT'S WATCH",
        description=(
            f"**Welcome, {member.mention}**\n"
            f"You have reached the Wall — where legends are forged <#{TAKE_THE_BLACK}>\n\n"
            f"If you've any FA concerns feel free to dm our FA <@{PRAT_USER_ID}> <@{KAZAMI_USER_ID}>"
        ),
        color=0x000000,
        timestamp=datetime.datetime.now(datetime.UTC)
    )
    embed.set_footer(text="Brought to you by The Night's Watch")

    try:
        file = discord.File("welcome-banner.png", filename="welcome-banner.png")
        embed.set_image(url="attachment://welcome-banner.png")
        await channel.send(content=f"Welcome! {member.mention}", embed=embed, file=file)
    except FileNotFoundError:
        await channel.send(content=f"Welcome! {member.mention}", embed=embed)

@tree.command(name="welcome", description="Set the welcome channel")
@app_commands.checks.has_permissions(administrator=True)
async def welcome(interaction: discord.Interaction, channel: discord.TextChannel):
    config = {}
    try:
        with open("config.json", "r") as f:
            config = json.load(f) or {}
    except FileNotFoundError:
        config = {}
    except json.JSONDecodeError:
        config = {}

    config[str(interaction.guild.id)] = str(channel.id)
    with open("config.json", "w") as f:
        json.dump(config, f, indent=2)
    await interaction.response.send_message(f"✅ Welcome channel set to {channel.mention}", ephemeral=True)

token = os.getenv("TOKEN")
if not token:
    raise SystemExit("Missing TOKEN. Put TOKEN=... in your .env file (no quotes).")

bot.run(token)