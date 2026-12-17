import discord
import os

intents = discord.Intents.default()
intents.members = True
intents.message_content = True

client = discord.Client(intents=intents)

PREFIX = "a!"
KOMUT_SUNUCU_ID = 1546137267104391239   # komutun çalıştığı sunucu
ANA_SUNUCU_ID   = 1580284585852272762   # rol kontrolünün yapıldığı sunucu
KONTROL_ROL_ID  = 1449003268951900312   # ana sunucuda kontrol edilen rol
SONUC_KANAL_ID  = 1583196827916701767   # sonuçların yazıldığı kanal


@client.event
async def on_ready():
    print(f"Bot aktif: {client.user}")


@client.event
async def on_message(message):
    if message.author.bot:
        return
    if not message.content.lower().startswith(PREFIX):
        return
    if not message.guild or message.guild.id != KOMUT_SUNUCU_ID:
        return

    command = message.content[len(PREFIX):].strip().lower().split()[0]

    if command == "kontrol":
        await handle_kontrol(message)


async def handle_kontrol(message):
    # Komutu sil, sessiz kal
    await message.delete()

    ana_sunucu = client.get_guild(ANA_SUNUCU_ID)
    komut_sunucu = client.get_guild(KOMUT_SUNUCU_ID)
    sonuc_kanal = client.get_channel(SONUC_KANAL_ID)

    if not ana_sunucu or not komut_sunucu or not sonuc_kanal:
        print("Sunucu veya kanala erişilemiyor.")
        return

    try:
        # Her iki sunucunun üyelerini çek
        await ana_sunucu.chunk()
        await komut_sunucu.chunk()

        # Ana sunucuda rolü olan kişiler
        roldekiler = [
            m for m in ana_sunucu.members
            if not m.bot and any(r.id == KONTROL_ROL_ID for r in m.roles)
        ]

        # Komut sunucusundaki kullanıcı ID'leri
        komut_sunucu_idler = {m.id for m in komut_sunucu.members if not m.bot}

        # Ana sunucuda rolü var ama komut sunucusunda yok
        eksikler = [m for m in roldekiler if m.id not in komut_sunucu_idler]

        if not eksikler:
            await sonuc_kanal.send("✅ Ana sunucuda rolü olan herkes komut sunucusunda mevcut.")
            return

        etiketler = [f"<@{m.id}> ({m.name})" for m in eksikler]

        # 1900 karakter sınırına göre parçala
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

    except Exception as e:
        print(f"Hata: {e}")


token = os.environ.get("DISCORD_TOKEN")
if not token:
    print("DISCORD_TOKEN environment variable eksik!")
    exit(1)

client.run(token)
