import discord
from discord.ext import commands
from datetime import datetime
from discord.ui import View, Button
import re
import os
from keep_alive import keep_alive

# ------------------- KEEP ALIVE -------------------
keep_alive()  # mini serveur pour UptimeRobot

# ------------------- CONFIGURATION -------------------
intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

def is_admin(ctx):
    return ctx.author.guild_permissions.administrator

# ------------------- ÉVÉNEMENTS -------------------
@bot.event
async def on_ready():
    print(f"✅ Le bot LA HONDA est connecté et prêt !")

BANNIERE_URL = "https://media.discordapp.net/attachments/1344402531270267012/1436160309365702736/f12d395f-c6fb-4d58-9e91-25ba127b6b22.png?ex=690e9804&is=690d4684&hm=3d09dadffe2310f59c6f392e288cc9105b96d0432b13b3a364e3dcc455d19c11&=&format=webp&quality=lossless&width=1280&height=1280"

async def send_embed(channel, titre, message, couleur):
    embed = discord.Embed(
        title=titre,
        description=message + "\n\n@everyone",
        color=couleur
    )
    embed.set_image(url=BANNIERE_URL)
    embed.set_footer(text=f"🕒 {datetime.now().strftime('%H:%M')}")
    msg = await channel.send(embed=embed, allowed_mentions=discord.AllowedMentions(everyone=True))
    return msg

# ------------------- TICKETS -------------------
class TicketView(View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(Button(label="🎫 Ouvrir un ticket", style=discord.ButtonStyle.green, custom_id="open_ticket"))

class CloseTicketView(View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(Button(label="🔒 Fermer le ticket", style=discord.ButtonStyle.red, custom_id="close_ticket"))

@bot.event
async def on_interaction(interaction: discord.Interaction):
    if interaction.type == discord.InteractionType.component:
        if interaction.data["custom_id"] == "open_ticket":
            guild = interaction.guild
            member = interaction.user
            ticket_name = f"ticket-{member.name}".lower()
            existing_channel = discord.utils.get(guild.text_channels, name=ticket_name)
            if existing_channel:
                await interaction.response.send_message(f"❌ Vous avez déjà un ticket ouvert : {existing_channel.mention}", ephemeral=True)
                return
            overwrites = {
                guild.default_role: discord.PermissionOverwrite(read_messages=False),
                member: discord.PermissionOverwrite(read_messages=True, send_messages=True)
            }
            for admin in guild.members:
                if admin.guild_permissions.administrator:
                    overwrites[admin] = discord.PermissionOverwrite(read_messages=True, send_messages=True)
            channel = await guild.create_text_channel(ticket_name, overwrites=overwrites)
            view = CloseTicketView()
            await channel.send(
                f"🎫 Bienvenue {member.mention}\n\n"
                "Expliquez ici pourquoi vous ouvrez ce ticket et indiquez obligatoirement :\n\n"
                "**Prénom_Nom** (ex. Jean_Dupont)\n"
                "**Pseudo IG / blase** (ex. Jean123)\n\n"
                "Ces informations sont nécessaires pour que je puisse vous attribuer les rôles. Merci.",
                view=view
            )
            await interaction.response.send_message(f"✅ Votre ticket a été créé : {channel.mention}", ephemeral=True)
        elif interaction.data["custom_id"] == "close_ticket":
            channel = interaction.channel
            await interaction.response.send_message("🔒 Fermeture du ticket...", ephemeral=True)
            await channel.delete()

# ------------------- COMMANDES ADMIN -------------------

@bot.command()
@commands.check(is_admin)
async def annonce(ctx, *, message):
    await ctx.message.delete()
    channel = discord.utils.get(ctx.guild.text_channels, name="📢𝗔𝗻𝗻𝗼𝗻𝗰𝗲")
    if channel:
        msg = await send_embed(channel, "📢 Nouvelle Annonce", message, discord.Color.red())
        await msg.pin()
        await ctx.send("✅ Annonce envoyée et épinglée !", delete_after=5)
    else:
        await ctx.send("❌ Le canal 📢𝗔𝗻𝗻𝗼𝗻𝗰𝗲 n'existe pas.", delete_after=5)

@bot.command()
@commands.check(is_admin)
async def bienvenue(ctx, *, message):
    await ctx.message.delete()
    channel = discord.utils.get(ctx.guild.text_channels, name="👋-bienvenue")
    if channel:
        embed = discord.Embed(title="👋 Message de Bienvenue", description=message + "\n\n@everyone", color=discord.Color.green())
        embed.set_footer(text=f"🕒 {datetime.now().strftime('%H:%M')}")
        file = None
        if ctx.message.attachments:
            attachment = ctx.message.attachments[0]
            file = await attachment.to_file()
            embed.set_image(url=f"attachment://{attachment.filename}")
        else:
            url_match = re.search(r"(https?://\S+\.(?:png|jpg|jpeg|gif|webp))", message)
            if url_match:
                embed.set_image(url=url_match.group(0))
        msg = await channel.send(embed=embed, file=file, allowed_mentions=discord.AllowedMentions(everyone=True))
        await msg.pin()
        await ctx.send("✅ Message de bienvenue envoyé et épinglé !", delete_after=5)
    else:
        await ctx.send("❌ Le canal 👋-bienvenue n'existe pas.", delete_after=5)

@bot.command()
@commands.check(is_admin)
async def reglement(ctx, *, message):
    await ctx.message.delete()
    channel = discord.utils.get(ctx.guild.text_channels, name="📜𝗥𝗲𝗴𝗹𝗲𝗺𝗲𝗻𝘁")
    if channel:
        embed = discord.Embed(title="📜 Règlement du Serveur", description=message + "\n\n@everyone", color=discord.Color.orange())
        file = None
        if ctx.message.attachments:
            attachment = ctx.message.attachments[0]
            file = await attachment.to_file()
            embed.set_image(url=f"attachment://{attachment.filename}")
        else:
            url_match = re.search(r"(https?://\S+\.(?:png|jpg|jpeg|gif|webp))", message)
            if url_match:
                embed.set_image(url=url_match.group(0))
        msg = await channel.send(embed=embed, file=file, allowed_mentions=discord.AllowedMentions(everyone=True))
        await msg.pin()
        await ctx.send("✅ Règlement envoyé et épinglé !", delete_after=5)
    else:
        await ctx.send("❌ Le canal 📜𝗥𝗲𝗴𝗹𝗲𝗺𝗲𝗻𝘁 n'existe pas.", delete_after=5)

@bot.command()
@commands.check(is_admin)
async def presence(ctx, *, message):
    await ctx.message.delete()
    channel = discord.utils.get(ctx.guild.text_channels, name="🟢・présence")
    if channel:
        msg = await send_embed(channel, "🟢 Présence", message, discord.Color.green())
        await msg.add_reaction("✅")
        await ctx.send("✅ Message de présence envoyé !", delete_after=5)
    else:
        await ctx.send("❌ Le canal 🟢・présence n'existe pas.", delete_after=5)

@bot.command()
@commands.check(is_admin)
async def reunion(ctx, *, message):
    await ctx.message.delete()
    channel = discord.utils.get(ctx.guild.text_channels, name="🎙️・réunion-honda")
    if channel:
        msg = await send_embed(channel, "🎙️ Réunion LA HONDA", message, discord.Color.blue())
        await msg.pin()
        await ctx.send("✅ Annonce de réunion envoyée et épinglée !", delete_after=5)
    else:
        await ctx.send("❌ Le canal 🎙️・réunion-honda n'existe pas.", delete_after=5)

@bot.command()
@commands.check(is_admin)
async def purge(ctx, amount: int = None):
    await ctx.message.delete()
    if not amount:
        await ctx.channel.purge()
        await ctx.send("🧹 Canal entièrement nettoyé !", delete_after=5)
    else:
        await ctx.channel.purge(limit=amount + 1)
        await ctx.send(f"🧹 {amount} messages supprimés !", delete_after=5)

@bot.command()
@commands.check(is_admin)
async def coffre(ctx, *, message):
    channel = discord.utils.get(ctx.guild.text_channels, name="🔫・coffres")
    if not channel:
        await ctx.send("❌ Le canal 🔫・coffres n'existe pas.", delete_after=5)
        return
    embed = discord.Embed(title="📦 Coffre du jour", description=message + "\n\n@everyone", color=discord.Color.gold())
    embed.set_footer(text=f"🕒 {datetime.now().strftime('%H:%M')}")
    file = None
    if ctx.message.attachments:
        attachment = ctx.message.attachments[0]
        file = await attachment.to_file()
        embed.set_image(url=f"attachment://{attachment.filename}")
    else:
        url_match = re.search(r"(https?://\S+\.(?:png|jpg|jpeg|gif|webp))", message)
        if url_match:
            embed.set_image(url=url_match.group(0))
    await channel.send(embed=embed, file=file, allowed_mentions=discord.AllowedMentions(everyone=True))
    await ctx.send("✅ Annonce du coffre envoyée !", delete_after=5)

@bot.command()
@commands.check(is_admin)
async def musique(ctx, *, message):
    await ctx.message.delete()
    channel = discord.utils.get(ctx.guild.text_channels, name="🎵・musique")
    if not channel:
        await ctx.send("❌ Le canal 🎵・musique n'existe pas.", delete_after=5)
        return
    lien = re.search(r"(https?://\S+)", message)
    lien_musique = lien.group(0) if lien else None
    description = message.replace(lien_musique, "").strip() if lien_musique else message
    embed = discord.Embed(
        title="🎶 Nouvelle Musique LA HONDA",
        description=(description + f"\n\n🔗 [Voir le post original]({lien_musique})\n\n@everyone") if lien_musique else description + "\n\n@everyone",
        color=discord.Color.purple()
    )
    embed.set_footer(text=f"🕒 {datetime.now().strftime('%H:%M')}")
    file = None
    if ctx.message.attachments:
        attachment = ctx.message.attachments[0]
        file = await attachment.to_file()
        embed.set_image(url=f"attachment://{attachment.filename}")
    else:
        img_url = re.search(r"(https?://\S+\.(?:png|jpg|jpeg|gif|webp))", message)
        if img_url:
            embed.set_image(url=img_url.group(0))
    if file:
        await channel.send(embed=embed, file=file, allowed_mentions=discord.AllowedMentions(everyone=True))
    else:
        await channel.send(embed=embed, allowed_mentions=discord.AllowedMentions(everyone=True))
    await ctx.send("✅ Annonce musicale envoyée !", delete_after=5)

@bot.command()
async def aide(ctx):
    embed = discord.Embed(title="📖 Commandes disponibles", description="""
**Commandes administrateur :**
> 🔴 `!annonce [message]`
> 🔵 `!reunion [message]`
> 🟢 `!bienvenue [message]`
> 🟠 `!reglement [message]`
> 🟢 `!presence [message]`
> 🟡 `!coffre [message]`
> 🟣 `!musique [message]`
> ⚪ `!purge [nombre]`

⚙️ Seuls les administrateurs peuvent utiliser ces commandes.
""", color=discord.Color.blurple())
    embed.set_image(url=BANNIERE_URL)
    embed.set_footer(text=f"🕒 {datetime.now().strftime('%H:%M')}")
    await ctx.send(embed=embed)

# ------------------- LANCEMENT -------------------
bot.run(os.getenv("DISCORD_TOKEN"))
