from dotenv import load_dotenv
load_dotenv()

import discord
from discord import app_commands
import random
import requests
import os

# -------- CONFIGURAÇÕES --------
GUILD_ID = 1051324890105516082  # Substitua pelo seu servidor
OMDB_API_KEY = "9cc4cfcf9d70a6fa3a662bd9b908293a"      # Sua chave OMDB

# -------- BOT --------
class MeuBot(discord.Client):
    def __init__(self):
        intents = discord.Intents.all()
        super().__init__(intents=intents)
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        # Sincroniza os comandos no servidor específico
        guild = discord.Object(id=GUILD_ID)
        await self.tree.sync(guild=guild)
        print("✅ Comandos sincronizados no servidor!")

    async def on_ready(self):
        print(f"✅ Bot {self.user} ligado com sucesso!")


bot = MeuBot()

# -------- COMANDO /sorteio --------
@bot.tree.command(
    name="sorteio",
    description="Sorteia equipes com os membros da call",
    guild=discord.Object(id=GUILD_ID)
)
@app_commands.describe(equipes="Quantidade de equipes")
async def sorteio(interaction: discord.Interaction, equipes: int):
    await interaction.response.defer()

    # Verifica se o usuário está em uma call
    if not interaction.user.voice:
        await interaction.followup.send("❌ Você precisa estar em uma call.")
        return

    canal_voz = interaction.user.voice.channel
    membros = [m for m in canal_voz.members if not m.bot]

    if equipes < 2:
        await interaction.followup.send("❌ Mínimo 2 equipes.")
        return

    if equipes > len(membros):
        await interaction.followup.send("❌ Número de equipes maior que membros na call.")
        return

    random.shuffle(membros)

    times = [[] for _ in range(equipes)]
    for i, membro in enumerate(membros):
        times[i % equipes].append(membro)

    resposta = f"🎲 **SORTEIO REALIZADO** 🎲\n🔊 Canal: **{canal_voz.name}**\n\n"
    for i, time in enumerate(times, start=1):
        resposta += f"🏆 **Equipe {i}** ({len(time)} pessoas)\n"
        resposta += "\n".join(m.mention for m in time)
        resposta += "\n\n"

    await interaction.followup.send(resposta)

# -------- COMANDO /filme --------
@bot.tree.command(
    name="filme",
    description="Mostra informações e sinopse de um filme",
    guild=discord.Object(id=GUILD_ID)
)
@app_commands.describe(nome="Nome do filme")
async def filme(interaction: discord.Interaction, nome: str):
    await interaction.response.defer()

    url = f"http://www.omdbapi.com/?t={nome}&apikey={OMDB_API_KEY}&plot=full"
    resposta = requests.get(url).json()

    if resposta.get("Response") == "False":
        await interaction.followup.send("❌ Filme não encontrado.")
        return

    embed = discord.Embed(
        title=f"🎬 {resposta['Title']} ({resposta['Year']})",
        description=resposta['Plot'],
        color=discord.Color.blue()
    )

    if resposta.get("Poster") != "N/A":
        embed.set_thumbnail(url=resposta["Poster"])

    embed.add_field(name="🎭 Gênero", value=resposta.get("Genre", "N/A"), inline=True)
    embed.add_field(name="🎥 Diretor", value=resposta.get("Director", "N/A"), inline=True)
    embed.add_field(name="⭐ IMDb", value=resposta.get("imdbRating", "N/A"), inline=True)
    embed.add_field(name="👥 Atores", value=resposta.get("Actors", "N/A"), inline=False)

    await interaction.followup.send(embed=embed)


bot.run(os.getenv("DISCORD_TOKEN"))

