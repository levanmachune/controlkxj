import discord
import os

intents = discord.Intents.default()
intents.members = True
intents.message_content = True

client = discord.Client(intents=intents)

PREFIX = "a!"
KOMUT_SUNUCU_ID = 1546137267104391239
ANA_SUNUCU_ID   = 1444678399909040262
KONTROL_ROL_ID  = 1449003268951900312
SONUC_KANAL_ID  = 1583196827916701767


@client.event
async def on_ready():
    print(f"Bot aktif: {client.user}")


@client.event
async def on_message(message):
    if message.author.bot:
        return
    if not message.guild:
        return
    if message.guild.id != KOMUT_SUNUCU_ID:
        return
    if not message.content.lower().startswith(PREFIX):
        return

    command = message.content[len(PREFIX):].strip().lower().split()[0]

    if command == "kontrol":
        try:
            await message.delete()
        except Exception:
            pass
        await handle_kontrol()


async def handle_kontrol():
    sonuc_kanal = await client.fetch_channel(SONUC_KANAL_ID)
    if not sonuc_kanal:
        print("Sonuc kanali bulunamadi")
        return

    try:
        ana_sunucu = await client.fetch_guild(ANA_SUNUCU_ID)
        komut_sunucu = await client.fetch_guild(KOMUT_SUNUCU_ID)
    except Exception as e:
        print(f"Sunucu fetch hatasi: {e}")
        await sonuc_kanal.send(f"❌ Sunucuya erişilemedi: `{e}`")
        return

    ana_uyeler = [m async for m in ana_sunucu.fetch_members(limit=None)]
    komut_uyeler = [m async for m in komut_sunucu.fetch_members(limit=None)]

    roldekiler = [m for m in ana_uyeler if not m.bot and any(r.id == KONTROL_ROL_ID for r in m.roles)]
    komut_idler = {m.id for m in komut_uyeler if not m.bot}
    eksikler = [m for m in roldekiler if m.id not in komut_idler]

    if not eksikler:
        await sonuc_kanal.send("✅ Ana sunucuda rolü olan herkes komut sunucusunda mevcut.")
        return

    etiketler = [f"<@{m.id}> ({m.name})" for m in eksikler]

    chunks = []
    current = f"⚠️ **Ana sunucuda rolü var ama komut sunucusunda olmayan {len(eksikler)} kişi:**\n"
    for etiket in etiketler:
        if len(current) + len(etiket) + 1 > 1900:
            chunks.append(current)
            current = etiket
        else:
            current += "\n" + etiket
    if current:
        chunks.append(current)

    for chunk in chunks:
        await sonuc_kanal.send(chunk)


token = os.environ.get("DISCORD_TOKEN")
if not token:
    print("DISCORD_TOKEN eksik!")
    exit(1)

client.run(token)
