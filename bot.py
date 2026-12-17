import discord
import os
import asyncio

intents = discord.Intents.default()
intents.members = True
intents.message_content = True

client = discord.Client(intents=intents)

PREFIX = "a!"
KOMUT_SUNUCU_ID = 1546137267104391239
ANA_SUNUCU_ID   = 1580284585852272762
KONTROL_ROL_ID  = 1449003268951900312
SONUC_KANAL_ID  = 1583196827916701767


@client.event
async def on_ready():
    print(f"Bot aktif: {client.user}")
    for g in client.guilds:
        print(f"  Sunucu: {g.name} ({g.id})")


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
    print(f"Komut alindi: {command}")

    if command == "kontrol":
        try:
            await message.delete()
        except Exception:
            pass
        await handle_kontrol()


async def handle_kontrol():
    print("handle_kontrol basladi")

    sonuc_kanal = client.get_channel(SONUC_KANAL_ID)
    if not sonuc_kanal:
        print(f"Sonuc kanali bulunamadi: {SONUC_KANAL_ID}")
        return

    ana_sunucu = client.get_guild(ANA_SUNUCU_ID)
    if not ana_sunucu:
        print(f"Ana sunucu bulunamadi: {ANA_SUNUCU_ID}")
        await sonuc_kanal.send("❌ Ana sunucuya erişemiyorum.")
        return

    komut_sunucu = client.get_guild(KOMUT_SUNUCU_ID)
    if not komut_sunucu:
        print(f"Komut sunucu bulunamadi: {KOMUT_SUNUCU_ID}")
        await sonuc_kanal.send("❌ Komut sunucusuna erişemiyorum.")
        return

    print(f"Ana sunucu uye sayisi (onceki): {len(ana_sunucu.members)}")
    print(f"Komut sunucu uye sayisi (onceki): {len(komut_sunucu.members)}")

    # Üyeleri fetch et
    ana_uyeler = [m async for m in ana_sunucu.fetch_members(limit=None)]
    komut_uyeler = [m async for m in komut_sunucu.fetch_members(limit=None)]

    print(f"Ana sunucu uye sayisi: {len(ana_uyeler)}")
    print(f"Komut sunucu uye sayisi: {len(komut_uyeler)}")

    # Ana sunucuda rolü olanlar
    roldekiler = [m for m in ana_uyeler if not m.bot and any(r.id == KONTROL_ROL_ID for r in m.roles)]
    print(f"Roldekiler: {len(roldekiler)}")

    # Komut sunucusundaki ID'ler
    komut_idler = {m.id for m in komut_uyeler if not m.bot}

    # Rolü var ama komut sunucusunda yok
    eksikler = [m for m in roldekiler if m.id not in komut_idler]
    print(f"Eksikler: {len(eksikler)}")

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

    print("Kontrol tamamlandi.")


token = os.environ.get("DISCORD_TOKEN")
if not token:
    print("DISCORD_TOKEN eksik!")
    exit(1)

client.run(token)
