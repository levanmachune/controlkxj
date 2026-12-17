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
    try:
        sonuc_kanal = await client.fetch_channel(SONUC_KANAL_ID)
    except Exception as e:
        print(f"Kanal hatasi: {e}")
        return

    try:
        ana_sunucu = await client.fetch_guild(ANA_SUNUCU_ID)
        komut_sunucu = await client.fetch_guild(KOMUT_SUNUCU_ID)
    except Exception as e:
        await sonuc_kanal.send(f"❌ Sunucuya erişilemedi: `{e}`")
        return

    ana_uyeler = [m async for m in ana_sunucu.fetch_members(limit=None)]
    komut_uyeler = [m async for m in komut_sunucu.fetch_members(limit=None)]

    # Ana sunucuda rolü olanların ID seti
    roldeki_idler = {
        m.id for m in ana_uyeler
        if not m.bot and any(r.id == KONTROL_ROL_ID for r in m.roles)
    }

    # Komut sunucusunda olan ama ana sunucuda rolü olmayanlar
    eksikler = [m for m in komut_uyeler if not m.bot and m.id not in roldeki_idler]

    if not eksikler:
        await sonuc_kanal.send("✅ Komut sunucusundaki herkesin ana sunucuda rolü var.")
        return

    etiketler = [f"<@{m.id}> ({m.name})" for m in eksikler]
    chunks = []
    current = f"⚠️ **Komut sunucusunda var ama ana sunucuda rolü olmayan {len(eksikler)} kişi:**\n"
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
