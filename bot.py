import os
import discord
from discord import option
from dotenv import load_dotenv

load_dotenv()

intents = discord.Intents.default()
bot = discord.Bot(intents=intents)


class SpamView(discord.ui.View):
    def __init__(self, spam_message: str):
        # timeout=None keeps the button alive forever — every click works
        super().__init__(timeout=None)
        self.spam_message = spam_message

    @discord.ui.button(label="✅ Confirm — Send it!", style=discord.ButtonStyle.danger)
    async def confirm_button(
        self, button: discord.ui.Button, interaction: discord.Interaction
    ):
        await interaction.response.defer()

        channel = interaction.channel
        for _ in range(5):
            try:
                # Bot is in the server — send as a standalone bot message
                # (no username attribution)
                await channel.send(self.spam_message)
            except Exception:
                # Bot is NOT in the server (user-install context) or DM —
                # fall back to interaction followup, still sent as the bot
                await interaction.followup.send(self.spam_message)


@bot.slash_command(
    name="go",
    description="Spam a message 5 times",
    # Works when bot is invited to a server OR when user has added it to their account
    integration_types={
        discord.IntegrationType.guild_install,
        discord.IntegrationType.user_install,
    },
    # Works in servers, DMs with the bot, and private/group DMs
    contexts={
        discord.InteractionContextType.guild,
        discord.InteractionContextType.bot_dm,
        discord.InteractionContextType.private_channel,
    },
)
@option("message", description="The message to spam", required=True)
async def go(ctx: discord.ApplicationContext, message: str):
    view = SpamView(spam_message=message)

    # ephemeral=True → only the person who ran /go can see this button
    await ctx.respond(
        f"📢 Ready to spam:\n> {message}\n\nClick **Confirm** to send it 5 times.",
        view=view,
        ephemeral=True,
    )


bot.run(os.environ["DISCORD_TOKEN"])
