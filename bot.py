import discord
import os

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
    print(f"Sunucular: {[g.name for g in client.guilds]}")


@client.event
async def on_message(message):
    print(f"Mesaj alındı: '{message.content}' | Sunucu: {message.guild.id if message.guild else 'DM'} | Yazar: {message.author}")
    if message.author.bot:
        return
    if not message.content.lower().startswith(PREFIX):
        return
    if not message.guild or message.guild.id != KOMUT_SUNUCU_ID:
        print(f"Komut yanlış sunucudan geldi: {message.guild.id if message.guild else 'DM'}")
        return

    command = message.content[len(PREFIX):].strip().lower().split()[0]
    print(f"Komut: {command}")

    if command == "kontrol":
        await handle_kontrol(message)


async def handle_kontrol(message):
    await message.delete()
    print("Kontrol başladı...")

    ana_sunucu = client.get_guild(ANA_SUNUCU_ID)
    komut_sunucu = client.get_guild(KOMUT_SUNUCU_ID)
    sonuc_kanal = client.get_channel(SONUC_KANAL_ID)

    print(f"Ana sunucu: {ana_sunucu}")
    print(f"Komut sunucu: {komut_sunucu}")
    print(f"Sonuç kanal: {sonuc_kanal}")

    if not ana_sunucu:
        print("HATA: Ana sunucuya erişilemiyor!")
        return
    if not komut_sunucu:
        print("HATA: Komut sunucusuna erişilemiyor!")
        return
    if not sonuc_kanal:
        print("HATA: Sonuç kanalına erişilemiyor!")
        return

    try:
        print("Üyeler çekiliyor...")
        await ana_sunucu.chunk()
        await komut_sunucu.chunk()

        roldekiler = [
            m for m in ana_sunucu.members
            if not m.bot and any(r.id == KONTROL_ROL_ID for r in m.roles)
        ]
        print(f"Ana sunucuda rolü olan: {len(roldekiler)} kişi")

        komut_sunucu_idler = {m.id for m in komut_sunucu.members if not m.bot}
        print(f"Komut sunucusunda üye sayısı: {len(komut_sunucu_idler)}")

        eksikler = [m for m in roldekiler if m.id not in komut_sunucu_idler]
        print(f"Eksik kişi sayısı: {len(eksikler)}")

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

        print("Kontrol tamamlandı.")

    except Exception as e:
        print(f"HATA: {e}")
        import traceback
        traceback.print_exc()


token = os.environ.get("DISCORD_TOKEN")
if not token:
    print("DISCORD_TOKEN environment variable eksik!")
    exit(1)

client.run(token)
