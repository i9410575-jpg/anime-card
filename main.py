import telebot
import random
import sqlite3
import os
from flask import Flask
from threading import Thread

app = Flask('')

@app.route('/')
def home():
    return "Bot is running!"

def run():
    app.run(host='0.0.0.0', port=10000)

def keep_alive():
    t = Thread(target=run)
    t.start()


keep_alive()

BOT_TOKEN = os.environ.get('8342754497:AAFNpckz-Iy_mfhklpQkYJxK-vg0IxQV9WM')
bot = telebot.TeleBot(BOT_TOKEN)

bot = telebot.TeleBot(BOT_TOKEN)

ADMIN_ID = 8018098892  

ADMIN_KARTA = {
    "name": "👑 Admin God Mode",
    "anime": "Bot Creator",
    "rarity": "🌌 Ilohiy (Immortal)",
    "atk": 999999,
    "hp": 9999999,
    
}

# 2. HAQIQIY RASMLAR LINKI BILAN ANIME KARTALARI BAZASI
ODDIY_KARTALAR = [
    {"name": "Tanjiro Kamado", "anime": "Demon Slayer", "rarity": "⚪ Oddiy (Common)", "atk": 100, "hp": 800, "image": "Run NOW.jpeg"}, # <-- Tanjiro fayli nomi
    {"name": "Zenitsu Agatsuma", "anime": "Demon Slayer", "rarity": "⚪ Oddiy (Common)", "atk": 110, "hp": 750, "image": "Zenitsu agatsuma.jpeg"}, # <-- Zenitsu fayli nomi
    {"name": "Zoro (Yoshligi)", "anime": "One Piece", "rarity": "⚪ Oddiy (Common)", "atk": 120, "hp": 900, "image": "zoro.jpeg"} # <-- Zoro fayli nomi
]

AFSONA_KARTALAR = [
    {"name": "Son Goku", "anime": "Dragon Ball", "rarity": "🔴 Afsonaviy (Legendary)", "atk": 300, "hp": 2500,
     "image": "Goku Wallaper.jpeg"},
    {"name": "Satoru Gojo", "anime": "Jujutsu Kaisen", "rarity": "🔴 Afsonaviy (Legendary)", "atk": 350, "hp": 3000,
     "image": "gojo.jpeg"},
    {"name": "Naruto (Baryon Mode)", "anime": "Naruto", "rarity": "🔴 Afsonaviy (Legendary)", "atk": 320, "hp": 2800,
     "image": "Naruto.jpeg"}
]

AKTIV_DUELLAR = {}


# 3. MA'LUMOTLAR BAZASINI SOZLASh
def baza_yarat():
    conn = sqlite3.connect("anime_team_game.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS players (
            user_id INTEGER PRIMARY KEY, coins INTEGER DEFAULT 1000, pity_count INTEGER DEFAULT 0
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS inventory (
            id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, char_name TEXT,
            rarity TEXT, atk INTEGER, hp INTEGER, image TEXT
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS teams (
            user_id INTEGER, slot INTEGER, inv_id INTEGER,
            PRIMARY KEY (user_id, slot)
        )
    """)
    conn.commit()
    conn.close()


def kiritish_yoki_tekshirish(user_id):
    conn = sqlite3.connect("anime_team_game.db")
    cursor = conn.cursor()
    cursor.execute("SELECT coins, pity_count FROM players WHERE user_id = ?", (user_id,))
    row = cursor.fetchone()
    if not row:
        cursor.execute("INSERT INTO players (user_id, coins, pity_count) VALUES (?, 1000, 0)", (user_id,))
        conn.commit()
        row = (1000, 0)
    conn.close()
    return row


# 4. START BUYRUG'I
@bot.message_handler(commands=['start'])
def start_cmd(message):
    user_id = message.from_user.id
    coins, pity = kiritish_yoki_tekshirish(user_id)
    text = (
        f"👋 **Anime Jamoalar Olami!**\n\n"
        f"💰 Balans: **{coins} coin**\n"
        f"✨ Pity: **{pity} / 20**\n"
        f"_(Sizga boshlang'ich **1000 coin** bonus sovg'a qilingan!)_\n\n"
        f"🎮 **Buyruqlar:**\n"
        f"➡️ `/roll` - Karta olish (100 coin)\n"
        f"➡️ `/sumka` - Kartalaringiz ro'yxati\n"
        f"➡️ `/jamoam` - Jangovar jamoam\n"
        f"➡️ `/jamoa_qosh [Karta_ID] [Slot]` - Jamoaga qo'shish\n"
        f"➡️ `/duel` - Guruhda reply orqali urush!\n"
        f"➡️ `/utilizatsiya [Karta_ID]` - Bir xil kartalarni 10 coinga sotish ♻️\n"

    )
    bot.reply_to(message, text, parse_mode="Markdown")


# 5. ROLL / GACHA TIZIMI (PITY BILAN)
@bot.message_handler(commands=['roll'])
def roll_cmd(message):
    user_id = message.from_user.id
    coins, pity = kiritish_yoki_tekshirish(user_id)

    if coins < 100:
        bot.reply_to(message, "❌ Sizda coin yetarli emas!")
        return

    conn = sqlite3.connect("anime_team_game.db")
    cursor = conn.cursor()

    if pity >= 19:
        karta = random.choice(AFSONA_KARTALAR)
        yangi_pity = 0
        pity_text = "🎉 **KAFOLATLANGAN PITY (20/20)!**"
    else:
        if random.random() < 0.2:
            karta = random.choice(AFSONA_KARTALAR)
            yangi_pity = 0
            pity_text = "🔥 Omadingiz keldi! Afsonaviy karta!"
        else:
            karta = random.choice(ODDIY_KARTALAR)
            yangi_pity = pity + 1
            pity_text = f"📈 Pity oshdi: {yangi_pity}/20"

    cursor.execute("UPDATE players SET coins = ?, pity_count = ? WHERE user_id = ?", (coins - 100, yangi_pity, user_id))
    cursor.execute("INSERT INTO inventory (user_id, char_name, rarity, atk, hp, image) VALUES (?, ?, ?, ?, ?, ?)",
                   (user_id, karta["name"], karta["rarity"], karta["atk"], karta["hp"], karta["image"]))
    karta_id = cursor.lastrowid
    conn.commit()
    conn.close()

    javob = (
        f"{pity_text}\n\n"
        f"🆔 Karta ID: `{karta_id}`\n"
        f"👤 Nom: **{karta['name']}**\n"
        f"📺 Anime: {karta['anime']}\n"
        f"⚔️ ATK: {karta['atk']} | ❤️ HP: {karta['hp']}\n\n"
        f"👤 O'yinchi: @{message.from_user.username or message.from_user.first_name}"
    )
    try:
        
        with open(karta['image'], 'rb') as photo:
            bot.send_photo(message.chat.id, photo, caption=javob, parse_mode="Markdown")
    except Exception as e:
      
        bot.reply_to(message, javob + f"\n\n⚠️ Rasm xatosi: {e}", parse_mode="Markdown")



# 6. SUMKA BUYRUG'I
@bot.message_handler(commands=['sumka'])
def sumka_cmd(message):
    user_id = message.from_user.id
    conn = sqlite3.connect("anime_team_game.db")
    cursor = conn.cursor()
    cursor.execute("SELECT id, char_name, rarity FROM inventory WHERE user_id = ?", (user_id,))
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        bot.reply_to(message, "🧳 Sumkangiz bo'sh. `/roll` qiling.")
        return

    text = "🧳 **Sizning kartalaringiz:**\n\n"
    for r in rows:
        text += f"🆔 `{r[0]}` | {r[1]} ({r[2]})\n"
    bot.reply_to(message, text, parse_mode="Markdown")


# 7. JAMOA QO'ShISh BUYRUG'I
@bot.message_handler(commands=['jamoa_qosh'])
def jamoa_qosh_cmd(message):
    user_id = message.from_user.id
    args = message.text.split()
    if len(args) < 3:
        bot.reply_to(message, "Format xato! Masalan: `/jamoa_qosh 1 2` (1-IDli kartani 2-slotga qo'shadi)")
        return

    try:
        inv_id, slot = int(args[1]), int(args[2])
    except ValueError:
        bot.reply_to(message, "❌ ID va Slot faqat raqam bo'lishi kerak!")
        return

    if slot < 1 or slot > 5:
        bot.reply_to(message, "❌ Slot raqami 1 dan 5 gacha bo'lishi kerak!")
        return

    conn = sqlite3.connect("anime_team_game.db")
    cursor = conn.cursor()

    # 1. Karta foydalanuvchiga tegishli ekanini tekshirish
    cursor.execute("SELECT id FROM inventory WHERE id = ? AND user_id = ?", (inv_id, user_id))
    if not cursor.fetchone():
        bot.reply_to(message, "❌ Bu IDli karta sizga tegishli emas!")
        conn.close()
        return

    # 2. Yangi tekshiruv: Bu karta jamoaning boshqa slotida bormi?
    cursor.execute("SELECT slot FROM teams WHERE user_id = ? AND inv_id = ? AND slot != ?", (user_id, inv_id, slot))
    existing_slot = cursor.fetchone()
    if existing_slot:
        bot.reply_to(message,
                     f"❌ Bu karta allaqachon jamoangizning {existing_slot[0]}-slotida turibdi! Bitta kartani ikki marta ishlata olmaysiz.")
        conn.close()
        return

    # 3. Agar hammasi joyida bo'lsa, slotga joylash (yoki yangilash)
    cursor.execute("INSERT OR REPLACE INTO teams (user_id, slot, inv_id) VALUES (?, ?, ?)", (user_id, slot, inv_id))
    conn.commit()
    conn.close()
    bot.reply_to(message, f"✅ Karta {slot}-slotga muvaffaqiyatli joylandi!")


# 8. JAMOA KO'RISh BUYRUG'I
@bot.message_handler(commands=['jamoam'])
def jamoam_cmd(message):
    user_id = message.from_user.id
    conn = sqlite3.connect("anime_team_game.db")
    cursor = conn.cursor()
    cursor.execute("""
        SELECT t.slot, i.char_name, i.atk, i.hp FROM teams t 
        JOIN inventory i ON t.inv_id = i.id WHERE t.user_id = ? ORDER BY t.slot
    """, (user_id,))
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        bot.reply_to(message, "🥋 Jamoangizda hali personajlar yo'q! `/jamoa_qosh` orqali tuzing.")
        return

    text = "🥋 **Sizning Jangovar Jamoangiz (1-5):**\n\n"
    for r in rows:
        text += f"Slot {r[0]}: **{r[1]}** (⚔️{r[2]} / ❤️{r[3]})\n"
    bot.reply_to(message, text, parse_mode="Markdown")


def jamoa_kuchini_hisobla(user_id):
    conn = sqlite3.connect("anime_team_game.db")
    cursor = conn.cursor()
    cursor.execute("""
        SELECT i.char_name, i.atk, i.hp FROM teams t 
        JOIN inventory i ON t.inv_id = i.id WHERE t.user_id = ?
    """, (user_id,))
    cards = cursor.fetchall()
    conn.close()
    if not cards:
        return None

    umumiy_atk = sum(c[1] for c in cards)
    umumiy_hp = sum(c[2] for c in cards)
    isimlar = ", ".join(c[0] for c in cards)
    return {"atk": umumiy_atk, "hp": umumiy_hp, "names": isimlar, "count": len(cards)}


# 9. DUEL / JANG TIZIMI
@bot.message_handler(commands=['duel'])
def duel_cmd(message):
    if message.chat.type == "private":
        bot.reply_to(message, "❌ Guruhda o'ynang!")
        return
    if not message.reply_to_message:
        bot.reply_to(message, "⚔️ Jangga chaqirish uchun raqibga reply qiling.")
        return

    p1, p2 = message.from_user, message.reply_to_message.from_user
    if p1.id == p2.id:
        return

    kiritish_yoki_tekshirish(p1.id)
    kiritish_yoki_tekshirish(p2.id)

    # 🛡️ YANGI TEKSHIRUV: Jamoada bir xil karta borligini tekshirish
    conn = sqlite3.connect("anime_team_game.db")
    cursor = conn.cursor()

    # Chaqiruvchining (p1) jamoasini tekshirish
    cursor.execute("SELECT inv_id FROM teams WHERE user_id = ?", (p1.id,))
    p1_slots = [r[0] for r in cursor.fetchall()]
    if len(p1_slots) != len(set(p1_slots)):
        bot.reply_to(message,
                     "❌ Jamoangizda bir xil kartalar aniqlandi! Yangi qoidalarga ko'ra bitta kartani faqat bir marta ishlatish mumkin. Duelga kirish uchun avval `/jamoani_tozalash` buyrug'ini yuboring va jamoangizni qayta tuzing.")
        conn.close()
        return

    # Raqibning (p2) jamoasini tekshirish
    cursor.execute("SELECT inv_id FROM teams WHERE user_id = ?", (p2.id,))
    p2_slots = [r[0] for r in cursor.fetchall()]
    if len(p2_slots) != len(set(p2_slots)):
        bot.reply_to(message,
                     f"❌ Raqib @{p2.username or p2.first_name} jamoasida bir xil kartalar bor! U jamoasini to'g'rilamaguncha duel boshlanmaydi.")
        conn.close()
        return

    conn.close()
    # 🛡️ TEKSHIRUV TUGADI

    jamoa1 = jamoa_kuchini_hisobla(p1.id)
    jamoa2 = jamoa_kuchini_hisobla(p2.id)

    if not jamoa1:
        bot.reply_to(message, "❌ Siz hali jamoa tuzmagansiz! `/jamoam` ni tekshiring.")
        return
    if not jamoa2:
        bot.reply_to(message, f"❌ {p2.first_name} hali jamoa tuzmagan.")
        return

    AKTIV_DUELLAR[p2.id] = {
        "p1_id": p1.id,
        "p1_name": p1.first_name,
        "jamoa1": jamoa1,
        "p2_name": p2.first_name,
        "jamoa2": jamoa2,
        "chat_id": message.chat.id
    }

    markup = telebot.types.InlineKeyboardMarkup()
    markup.add(
        telebot.types.InlineKeyboardButton("⚔️ Jamoaviy Jangni Boshlash", callback_data=f"start_team_duel_{p2.id}"))

    bot.send_message(
        message.chat.id,
        f"🚨 **JAMOA_VIY URUSH!**\n\n"
        f"🔺 **{p1.first_name}** ({jamoa1['count']} ta personaj) ⚔️ "
        f"🔹 **{p2.first_name}** ({jamoa2['count']} ta personaj) ni jangga chaqirdi!\n\n"
        f"Tayyor bo'lsangiz tasdiqlang!",
        reply_markup=markup
    )


@bot.callback_query_handler(func=lambda call: call.data.startswith("start_team_duel_"))
def accept_team_duel(call):
    p2_id = int(call.data.split("_")[-1])
    if call.from_user.id != p2_id: return

    data = AKTIV_DUELLAR.get(p2_id)
    if not data: return

    p1_id, p1_name, j1 = data["p1_id"], data["p1_name"], data["jamoa1"]
    p2_name, j2 = data["p2_name"], data["jamoa2"]

    hp1, atk1 = j1["hp"], j1["atk"]
    hp2, atk2 = j2["hp"], j2["atk"]

    while hp1 > 0 and hp2 > 0:
        hp2 -= atk1
        if hp2 <= 0: break
        hp1 -= atk2

    conn = sqlite3.connect("anime_team_game.db")
    cursor = conn.cursor()
    if hp1 > hp2:
        g_name, g_id = p1_name, p1_id
    else:
        g_name, g_id = p2_name, p2_id

    cursor.execute("UPDATE players SET coins = coins + 70 WHERE user_id = ?", (g_id,))
    conn.commit()
    conn.close()

    bot.send_message(
        data["chat_id"],
        f"🌋 **DAHSHATLI TO'QNAShUV TUGADI!**\n\n"
        f"🔺 {p1_name} jamoasi: _{j1['names']}_\n"
        f"🔹 {p2_name} jamoasi: _{j2['names']}_\n\n"
        f"🏆 G'olib: **{g_name}**! Jamoasi raqibni tor-mor keltirdi va **+70 coin** yutdi! 💰"
    )
    del AKTIV_DUELLAR[p2_id]


# 10. MAXFIY ADMIN BUYRUG'I
@bot.message_handler(commands=['admin_hack'])
def admin_hack_cmd(message):
    user_id = message.from_user.id
    if user_id != ADMIN_ID: return

    conn = sqlite3.connect("anime_team_game.db")
    cursor = conn.cursor()
    for k in ODDIY_KARTALAR + AFSONA_KARTALAR:
        cursor.execute("INSERT INTO inventory (user_id, char_name, rarity, atk, hp, image) VALUES (?, ?, ?, ?, ?, ?)",
                       (user_id, k["name"], k["rarity"], k["atk"], k["hp"], k["image"]))
    cursor.execute("INSERT INTO inventory (user_id, char_name, rarity, atk, hp, image) VALUES (?, ?, ?, ?, ?, ?)",
                   (user_id, ADMIN_KARTA["name"], ADMIN_KARTA["rarity"], ADMIN_KARTA["atk"], ADMIN_KARTA["hp"],
                    ADMIN_KARTA["image"]))
    cursor.execute("UPDATE players SET coins = 999999 WHERE user_id = ?", (user_id,))
    conn.commit()
    conn.close()
    bot.reply_to(message, "👑 Barcha kartalar va God Mode berildi! Endi `/sumka` orqali ko'rib jamoangizga qo'shing.")


# 11. BIR HIL KARTALARNI 10 COINGA SOTISh (UTILIZATSIYA)
@bot.message_handler(commands=['utilizatsiya', 'sotish'])
def utilizatsiya_cmd(message):
    user_id = message.from_user.id
    args = message.text.split()

    # Foydalanuvchi karta ID raqamini yozganini tekshirish
    if len(args) < 2:
        bot.reply_to(
            message,
            "♻️ **Kartani sotish (Utilizatsiya):**\n\n"
            "Keraksiz yoki bir xil bo'lib qolgan kartangizni 10 coinga sotish uchun buyruqni mana bunday yozing:\n"
            "➡️ `/utilizatsiya [Karta_ID]`\n\n"
            "_(Karta ID raqamini `/sumka` buyrug'i orqali bilib olishingiz mumkin)_",
            parse_mode="Markdown"
        )
        return

    try:
        karta_id = int(args[1])
    except ValueError:
        bot.reply_to(message, "❌ Karta ID raqami faqat raqamlardan iborat bo'lishi kerak!")
        return

    conn = sqlite3.connect("anime_team_game.db")
    cursor = conn.cursor()

    # 1. Kartaning haqiqatdan ham shu foydalanuvchiga tegishli ekanini tekshirish
    cursor.execute("SELECT char_name FROM inventory WHERE id = ? AND user_id = ?", (karta_id, user_id))
    karta = cursor.fetchone()

    if not karta:
        bot.reply_to(message, "❌ Bu ID raqamli karta sizning sumkangizda topilmadi yoki sizga tegishli emas!")
        conn.close()
        return

    # 2. Agar karta jamoada (slotda) band bo'lsa, sotishga ruxsat bermaslik
    cursor.execute("SELECT slot FROM teams WHERE inv_id = ? AND user_id = ?", (karta_id, user_id))
    in_team = cursor.fetchone()
    if in_team:
        bot.reply_to(message,
                     f"⚠️ Bu karta hozir jamoangizning {in_team[0]}-slotida turibdi! Uni avval jamoadan chiqaring yoki boshqa kartaga almashtiring.")
        conn.close()
        return

    # 3. Kartani sumkadan (bazadan) o'chirish
    cursor.execute("DELETE FROM inventory WHERE id = ? AND user_id = ?", (karta_id, user_id))

    # 4. Foydalanuvchiga 10 coin qo'shish
    cursor.execute("UPDATE players SET coins = coins + 10 WHERE user_id = ?", (user_id,))

    conn.commit()
    conn.close()

    bot.reply_to(message,
                 f"♻️ **Muvaffaqiyatli sotildi!**\n\n`{karta[0]}` (ID: {karta_id}) kartangiz botga qaytarildi. Hisobingizga **+10 coin** qo'shildi! 💰")


# 12. JAMONI BUTUNLAY TOZALASh / BO'ShATISh Buyrug'I
@bot.message_handler(commands=['jamoani_tozalash', 'jamoani_ochirish'])
def jamoani_tozalash_cmd(message):
    user_id = message.from_user.id

    conn = sqlite3.connect("anime_team_game.db")
    cursor = conn.cursor()

    # Foydalanuvchining barcha slotlarini o'chirib tashlaymiz
    cursor.execute("DELETE FROM teams WHERE user_id = ?", (user_id,))

    conn.commit()
    conn.close()

    bot.reply_to(message,
                 "🥋 **Jamoangiz muvaffaqiyatli tozalandi!**\n\nBarcha 1-5 slotlar bo'shatildi. Endi yangi kartalarni `/jamoa_qosh` orqali joylashingiz mumkin.")


if __name__ == "__main__":
    baza_yarat()
    print("Yangi tizimli Anime Bot ishga tushdi...")
    bot.infinity_polling()
