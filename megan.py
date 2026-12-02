import os
import datetime
import zoneinfo
import discord
from discord.ext import commands
from discord import app_commands

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

# Configuration IDs
ALLOWED_ROLE_ID = 1577174811111850087  # Host Role ID
ANNOUNCEMENT_CHANNEL_ID = 1577234276582424587  # #hosting•schedule channel ID
PING_ROLE_ID = 1577517569546391773  # Ping role ID (Edit this)
FORUM_CHANNEL_ID = 1577169147756945488  # Role Claim Forum Channel ID (Edit this)

DISCORD_DARK_GREY = discord.Color.from_rgb(47, 49, 54)
KATSEYE_LOGO = "<a:KatseyeLogo:1569053197471981728>"  # Use 'a:' if it's animated

# Tour Custom Emojis
WILDWORLD_EMOJI = "<:wildworld:1568816054048653484>"
COACHELLA_EMOJI = "🏜️"
BEAUTIFUL_CHAOS_EMOJI = "<:BeautifulChaos:1568868686532706415>"

# Standard 5-Member Lineup
BASE_MEMBERS_LIST = [
    ("<:SophiaDreamAnchor:1568743427368292493>", "Sophia"),
    ("<:DanielaGuardianShield:1568743139433521275>", "Daniela"),
    ("<:LaraLimitlessKey:1568743433256964100>", "Lara"),
    ("<:MeganDualCherry:1568743439124922368>", "Megan"),
    ("<:YoonchaeSoothingShell:1568743442601738250>", "Yoonchae")
]

# Additional Member for Beautiful Chaos Tour
MANON_MEMBER = ("<:ManonStellarTiara:1568743420644560929>", "Manon")

def is_host(interaction: discord.Interaction) -> bool:
    if isinstance(interaction.user, discord.Member):
        return any(role.id == ALLOWED_ROLE_ID for role in interaction.user.roles)
    return False

# Autocomplete handler returning Thread ID as string
async def forum_thread_autocomplete(
    interaction: discord.Interaction,
    current: str
) -> list[app_commands.Choice[str]]:
    forum_channel = interaction.guild.get_channel(FORUM_CHANNEL_ID) if interaction.guild else None
    if not forum_channel or not isinstance(forum_channel, discord.ForumChannel):
        return []

    choices = []
    for thread in forum_channel.threads:
        if current.lower() in thread.name.lower():
            choices.append(app_commands.Choice(name=thread.name, value=str(thread.id)))
        if len(choices) >= 25:
            break
            
    return choices

@bot.tree.command(name="host_session", description="Create a full hosting session announcement with lineup")
@app_commands.describe(
    tour_choice="Select the tour/concert concept to host",
    select_time="Select the session start time (Short Time format)",
    claim_thread="Select an active post from the Role Claim Forum",
    ping_option="Enable or disable the hosting role ping"
)
@app_commands.choices(
    tour_choice=[
        app_commands.Choice(name="WildWorld Tour", value="WildWorld Tour"),
        app_commands.Choice(name="Coachella", value="Coachella"),
        app_commands.Choice(name="Beautiful Chaos Tour", value="Beautiful Chaos Tour")
    ],
    select_time=[
        app_commands.Choice(name="1:00 PM", value="13:00"),
        app_commands.Choice(name="1:30 PM", value="13:30"),
        app_commands.Choice(name="2:00 PM", value="14:00"),
        app_commands.Choice(name="2:30 PM", value="14:30"),
        app_commands.Choice(name="3:00 PM", value="15:00"),
        app_commands.Choice(name="3:30 PM", value="15:30"),
        app_commands.Choice(name="4:00 PM", value="16:00"),
        app_commands.Choice(name="4:30 PM", value="16:30"),
        app_commands.Choice(name="5:00 PM", value="17:00"),
        app_commands.Choice(name="5:30 PM", value="17:30")
    ],
    ping_option=[
        app_commands.Choice(name="Yes (Enabled)", value="yes"),
        app_commands.Choice(name="No (Disabled)", value="no")
    ]
)
@app_commands.autocomplete(claim_thread=forum_thread_autocomplete)
async def host_session(
    interaction: discord.Interaction,
    tour_choice: app_commands.Choice[str],
    select_time: app_commands.Choice[str],
    claim_thread: str,
    ping_option: app_commands.Choice[str]
):
    if not is_host(interaction):
        await interaction.response.send_message("❌ Only hosts can post hosting announcements!", ephemeral=True)
        return

    # Lock base timezone to Eastern Time (EST/EDT)
    est_tz = zoneinfo.ZoneInfo("America/New_York")
    
    # Extract chosen hour/minute and pair with today's date in EST
    hour, minute = map(int, select_time.value.split(":"))
    today_est = datetime.datetime.now(est_tz).date()
    target_dt = datetime.datetime.combine(today_est, datetime.time(hour, minute), tzinfo=est_tz)
    
    # Calculate correct Unix timestamp anchored to EST
    unix_ts = int(target_dt.timestamp())

    # Format into Discord's dynamic short time tag
    formatted_time = f"<t:{unix_ts}:t>"

    # Build active lineup based on selected tour
    current_lineup = list(BASE_MEMBERS_LIST)

    # Match selected tour with its custom emoji and lineup rules
    if tour_choice.value == "WildWorld Tour":
        tour_display = f"WildWorld Tour {WILDWORLD_EMOJI}"
    elif tour_choice.value == "Coachella":
        tour_display = f"Coachella {COACHELLA_EMOJI}"
    elif tour_choice.value == "Beautiful Chaos Tour":
        tour_display = f"Beautiful Chaos Tour {BEAUTIFUL_CHAOS_EMOJI}"
        current_lineup.insert(0, MANON_MEMBER)  # Insert Manon above Sophia for Beautiful Chaos Tour
    else:
        tour_display = tour_choice.value

    # Formats as the interactive channel mention tag (<#CHANNEL_ID>)
    claim_text = f"claim your role here! ➜ <#{claim_thread}>"

    members_text = "\n".join([f"{emoji} {name} - OPEN" for emoji, name in current_lineup])

    # Header and ping condition (Edit server name here)
    if ping_option.value == "yes":
        message_content = f"# SERVER_NAME OFFICIAL HOSTING SESSION {KATSEYE_LOGO}\n<@&{PING_ROLE_ID}>"
    else:
        message_content = f"# SERVER_NAME OFFICIAL HOSTING SESSION {KATSEYE_LOGO}"

    embed = discord.Embed(
        description=f"### **{interaction.user.name}**\n\n"
                    f"**CONCERT:** {tour_display}\n"
                    f"**START TIME:** {formatted_time}\n"
                    f"-# (timestamps are automatically converted to your timezone!)\n"
                    f"**HOSTED BY:** {interaction.user.mention}\n\n"
                    f"{claim_text}\n\n"
                    f"<:pinkline:1569191707340308481><:pinkline:1569191707340308481> <a:KatseyeLogo:1569053197471981728> <:pinkline:1569191707340308481><:pinkline:1569191707340308481>\n\n"
                    f"**MEMBERS**\n"
                    f"{members_text}\n\n"
                    f"<:pinkline:1569191707340308481><:pinkline:1569191707340308481> <a:KatseyeLogo:1569053197471981728> <:pinkline:1569191707340308481><:pinkline:1569191707340308481>\n\n"
                    f"**BACKUPS**\n"
                    f"Slot 1 - OPEN\nSlot 2 - OPEN\nSlot 3 - OPEN\nSlot 4 - OPEN\nSlot 5 - OPEN\n\n"
                    f"<:pinkline:1569191707340308481><:pinkline:1569191707340308481> <a:KatseyeLogo:1569053197471981728> <:pinkline:1569191707340308481><:pinkline:1569191707340308481>\n\n"
                    f"**RULES**\n"
                    f"1. The **AUTO TECH** system will be instantly broken if you open the animation panel or type your name into it.\n"
                    f"2. Unless there is an absolute emergency, please stay for the full performance and refrain from leaving early.\n"
                    f"3. Be kind, upbeat, and friendly to all performers, employees, and spectators at all times.\n"
                    f"4. Before you participate, make sure you are well-known on the show's general process, including the necessary choreography, lyrics, cues, and emotes.\n"
                    f"5. Auto tech can only be operated by **THE HOST OF THE SERVER**. Please do not touch or contact with the auto-tech panel at all.",
        color=DISCORD_DARK_GREY
    )

    embed.set_thumbnail(url=interaction.user.display_avatar.url)
    # Edit footer server name & icon URL here
    embed.set_footer(text="SERVER_NAME • Official Hosting Management", icon_url="https://cdn.discordapp.com/attachments/1568727835999338551/1569137211939627109/1b703f8378306b3981a4b0f01d680ba4.jpg?ex=6af3ade8&is=6af25c68&hm=87c01c9f5b608455cb271de63466c1ef42135ccd0ae85e389edfc0b04f2e55c6&")

    channel = bot.get_channel(ANNOUNCEMENT_CHANNEL_ID) or interaction.channel
    await channel.send(content=message_content, embed=embed)
    await interaction.response.send_message("✅ Hosting session posted successfully!", ephemeral=True)

@bot.event
async def on_ready():
    for guild in bot.guilds:
        bot.tree.copy_global_to(guild=guild)
        await bot.tree.sync(guild=guild)
    print(f"Megan is online as {bot.user}")

bot.run("MTU3NzUyNjExMjM2MjMwMzU1OA.GHc3v0.aqJW_VMEes28xhyTSOoz6GRIlpMsHPPTLvShHY")