"""
🤖 بوت تلغرام تعليمي - Code Mate (نسخة مضمونة 100%)
"""

import logging
import sqlite3
import re
import os
from typing import Dict, List
from urllib.parse import urlparse, parse_qs
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

# ═══════════════════════════════════════════════════════════════
# ⚙️ الإعدادات
# ═══════════════════════════════════════════════════════════════

BOT_TOKEN = "8733361124:AAFn78O3Genjk8huwndj1uCG0oguvZHgsgs"  # ← غير هذا
ADMIN_ID = 12345678  # ← غير هذا

# ═══════════════════════════════════════════════════════════════
# 📚 الروابط
# ═══════════════════════════════════════════════════════════════

C_MATERIALS = [
    {"title": "C Programming - الدرس 1", "url": "https://drive.google.com/file/d/1mBKCRrPAtFfxFB1il2WOWMMBHObKc4qW/view?usp=sharing", "type": "file"},
    {"title": "C Programming - الدرس 2", "url": "https://drive.google.com/file/d/16pKkm0F0efg-tECACbFBlEcm3AAAxf14/view?usp=sharing", "type": "file"},
    {"title": "C Programming - الدرس 3", "url": "https://drive.google.com/file/d/15gb_SuBZ9gjtE9xsMAZMqUOEjLjtSJ7R/view?usp=sharing", "type": "file"},
    {"title": "C Programming - الدرس 4", "url": "https://drive.google.com/file/d/1Wmstem1_Rqmmx63P1jfVJUmxtyhLkyjM/view?usp=sharing", "type": "file"},
    {"title": "C Programming - الدرس 5", "url": "https://drive.google.com/file/d/1CRk_Bzitnpc2I1cdnwLMURJpBBnEFnnl/view?usp=sharing", "type": "file"},
    {"title": "C Programming - الدرس 6", "url": "https://drive.google.com/file/d/1iqyGS9NK048VbcbWDNuD_lIHrUsrKiRZ/view?usp=sharing", "type": "file"},
    {"title": "C Programming - الدرس 7", "url": "https://drive.google.com/file/d/1oKbzm1Ofa5K-EYnguOAdPMt5yrJZhclq/view?usp=sharing", "type": "file"},
    {"title": "📋 تمارين C مصححة", "url": "https://univ.ency-education.com/uploads/1/3/1/0/13102001/mi1an_algo-exercices_corriges.pdf", "type": "exercise"},
]

JAVA_MATERIALS = [
    {"title": "Java Basics - PDF", "url": "https://drive.uqu.edu.sa/_/yhafeef/files/JAVA%20Basics.pdf", "type": "file"},
    {"title": "🎥 د. عبدالرحمن الدسوقي - Java", "url": "http://www.youtube.com/@DesoukiEgypt", "type": "youtube"},
    {"title": "📋 تمارين Java مع الحلول", "url": "https://www.scribd.com/document/662868477/Java-Programming-Exercises-With-Solutions-PDF", "type": "exercise"},
]

SQL_MATERIALS = [
    {"title": "SQL Server Course", "url": "https://www.scribd.com/document/549293078/Cours-de-SQL-SERVER", "type": "file"},
    {"title": "🎥 د. عبدالرحمن الدسوقي - SQL", "url": "http://www.youtube.com/@DesoukiEgypt", "type": "youtube"},
]

ALGORITHMS_MATERIALS = [
    {"title": "Informatique 1 - Algorithme", "url": "https://fac.umc.edu.dz/fstech/cours/ST/Informatique1_Mezhoud.pdf", "type": "file"},
    {"title": "🎥 حسن الباهي - شرح الخوارزميات", "url": "http://www.youtube.com/@hassanbahi", "type": "youtube"},
    {"title": "🎥 Algorithmics by Zair - تمارين", "url": "http://www.youtube.com/@algorithmicsbyzair", "type": "youtube"},
    {"title": "📋 تمارين الخوارزميات مصححة (فرنسية)", "url": "https://univ.ency-education.com/uploads/1/3/1/0/13102001/mi1an_algo-exercices_corriges.pdf", "type": "exercise"},
]

# ═══════════════════════════════════════════════════════════════
# 🔧 معالج الروابط
# ═══════════════════════════════════════════════════════════════

class LinkHandler:
    @staticmethod
    def convert_google_drive(url: str) -> str:
        file_id = None
        match = re.search(r'/d/([a-zA-Z0-9_-]+)', url)
        if match:
            file_id = match.group(1)
        if not file_id:
            parsed = urlparse(url)
            qs = parse_qs(parsed.query)
            if 'id' in qs:
                file_id = qs['id'][0]
        if file_id:
            return f"https://drive.google.com/uc?export=download&id={file_id}"
        return url
    
    @staticmethod
    def process_url(url: str) -> str:
        if "drive.google.com" in url:
            return LinkHandler.convert_google_drive(url)
        return url

# ═══════════════════════════════════════════════════════════════
# 🗄️ قاعدة البيانات (مبسطة ومضمونة)
# ═══════════════════════════════════════════════════════════════

DB_NAME = "education_bot_v2.db"  # اسم جديد لتجنب التعارض

class Database:
    def __init__(self):
        # حذف قاعدة البيانات القديمة إذا وجدت (لإعادة الإنشاء)
        if os.path.exists(DB_NAME):
            os.remove(DB_NAME)
            print("🗑️ حذف قاعدة البيانات القديمة")
        
        self.conn = sqlite3.connect(DB_NAME, check_same_thread=False)
        self.cur = self.conn.cursor()
        self.setup()
    
    def setup(self):
        # إنشاء الجدول بالشكل الصحيح
        self.cur.execute("""
            CREATE TABLE materials (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                subject_code TEXT NOT NULL,
                title TEXT NOT NULL,
                url TEXT NOT NULL,
                material_type TEXT DEFAULT 'file',
                is_active INTEGER DEFAULT 1
            )
        """)
        self.conn.commit()
        self.load_data()
    
    def load_data(self):
        print("📥 جاري إدخال الروابط...")
        
        all_data = []
        
        for item in C_MATERIALS:
            url = LinkHandler.process_url(item['url']) if item['type'] == 'file' and 'drive.google.com' in item['url'] else item['url']
            all_data.append(("c", item['title'], url, item['type']))
        
        for item in JAVA_MATERIALS:
            url = LinkHandler.process_url(item['url']) if item['type'] == 'file' and 'drive.google.com' in item['url'] else item['url']
            all_data.append(("java", item['title'], url, item['type']))
        
        for item in SQL_MATERIALS:
            all_data.append(("sql", item['title'], item['url'], item['type']))
        
        for item in ALGORITHMS_MATERIALS:
            all_data.append(("algorithms", item['title'], item['url'], item['type']))
        
        self.cur.executemany("INSERT INTO materials (subject_code, title, url, material_type) VALUES (?, ?, ?, ?)", all_data)
        self.conn.commit()
        print(f"✅ تم إدخال {len(all_data)} رابط بنجاح!")
    
    def get_by_subject(self, subject: str) -> List[Dict]:
        self.cur.execute("SELECT title, url, material_type FROM materials WHERE subject_code = ? AND is_active = 1 ORDER BY material_type", (subject,))
        return [{"title": r[0], "url": r[1], "type": r[2]} for r in self.cur.fetchall()]
    
    def count_by_subject(self, subject: str) -> int:
        self.cur.execute("SELECT COUNT(*) FROM materials WHERE subject_code = ? AND is_active = 1", (subject,))
        return self.cur.fetchone()[0]
    
    def count_exercises(self, subject: str) -> int:
        self.cur.execute("SELECT COUNT(*) FROM materials WHERE subject_code = ? AND material_type = 'exercise' AND is_active = 1", (subject,))
        return self.cur.fetchone()[0]

db = Database()

# ═══════════════════════════════════════════════════════════════
# 🤖 البوت
# ═══════════════════════════════════════════════════════════════

SUBJECTS = {
    "c": ("🇨 لغة C", "c"),
    "java": ("☕ Java", "java"),
    "sql": ("🗄️ SQL", "sql"),
    "algo": ("🧮 خوارزميات", "algorithms"),
}

PRAYER = """
🤲 *لا تنسَ الدعاء لصاحب البوت*

"اللهم بارك له في علمه وعمله، 
واجعل هذا العمل خالصاً لوجهك الكريم"

📌 شارك البوت مع أصدقائك!
"""

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    
    counts = {k: db.count_by_subject(v[1]) for k, v in SUBJECTS.items()}
    exercises = {k: db.count_exercises(v[1]) for k, v in SUBJECTS.items()}
    
    text = f"""
🎓 *أهلاً بك {user.first_name} في Code Mate!*

📚 *المصادر:*
🇨 C: {counts['c']} (✏️ {exercises['c']} تمارين)
☕ Java: {counts['java']} (✏️ {exercises['java']} تمارين)
🗄️ SQL: {counts['sql']}
🧮 Algo: {counts['algo']} (✏️ {exercises['algo']} تمارين)

⚡ اختر المادة:
"""
    
    keyboard = [
        [InlineKeyboardButton(f"🇨 C ({counts['c']})", callback_data="sub:c"),
         InlineKeyboardButton(f"☕ Java ({counts['java']})", callback_data="sub:java")],
        [InlineKeyboardButton(f"🗄️ SQL ({counts['sql']})", callback_data="sub:sql"),
         InlineKeyboardButton(f"🧮 Algo ({counts['algo']})", callback_data="sub:algo")],
    ]
    
    if user.id == ADMIN_ID:
        keyboard.append([InlineKeyboardButton("⚙️ Admin", callback_data="admin")])
    
    markup = InlineKeyboardMarkup(keyboard)
    
    if update.message:
        await update.message.reply_text(text, reply_markup=markup, parse_mode="Markdown")
    else:
        await update.callback_query.edit_message_text(text, reply_markup=markup, parse_mode="Markdown")

async def show(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    code = query.data.split(":")[1]
    name, key = SUBJECTS[code]
    items = db.get_by_subject(key)
    
    if not items:
        await query.edit_message_text("❌ لا توجد مصادر")
        return
    
    files = [i for i in items if i['type'] == 'file']
    exercises = [i for i in items if i['type'] == 'exercise']
    youtube = [i for i in items if i['type'] == 'youtube']
    
    text = f"{name}\n\n"
    keyboard = []
    
    if files:
        text += "📚 *ملفات:*\n"
        for item in files:
            icon = "📁" if "drive.google.com" in item['url'] else "📄"
            keyboard.append([InlineKeyboardButton(f"{icon} {item['title'][:40]}", url=item['url'])])
    
    if exercises:
        if files:
            keyboard.append([InlineKeyboardButton("➖➖➖➖➖➖➖➖", callback_data="noop")])
        text += "\n✏️ *تمارين:*\n"
        for item in exercises:
            keyboard.append([InlineKeyboardButton(f"✏️ {item['title'][:40]}", url=item['url'])])
    
    if youtube:
        if exercises or files:
            keyboard.append([InlineKeyboardButton("➖➖➖➖➖➖➖➖", callback_data="noop")])
        text += "\n🎥 *YouTube:*\n"
        for item in youtube:
            keyboard.append([InlineKeyboardButton(f"🎬 {item['title'][:38]}", url=item['url'])])
    
    keyboard.append([InlineKeyboardButton("🔙 رجوع", callback_data="back")])
    
    await query.edit_message_text(text + "\nاضغط للفتح:", reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

async def back(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.callback_query.answer()
    await start(update, context)

async def noop(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.callback_query.answer()

async def admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if query.from_user.id != ADMIN_ID:
        await query.answer("❌", show_alert=True)
        return
    
    counts = {k: db.count_by_subject(v[1]) for k, v in SUBJECTS.items()}
    text = f"⚙️ *Admin*\n\n🇨 C: {counts['c']}\n☕ Java: {counts['java']}\n🗄️ SQL: {counts['sql']}\n🧮 Algo: {counts['algo']}\n\n{PRAYER}"
    
    keyboard = [[InlineKeyboardButton("🔙 Back", callback_data="back")]]
    await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

# ═══════════════════════════════════════════════════════════════
# 🚀 التشغيل
# ═══════════════════════════════════════════════════════════════

def main():
    logging.basicConfig(level=logging.WARNING)
    
    print("=" * 50)
    print("🚀 Code Mate Bot - النسخة المضمونة")
    print("=" * 50)
    
    try:
        app = Application.builder().token(BOT_TOKEN).build()
        
        app.add_handler(CommandHandler("start", start))
        app.add_handler(CallbackQueryHandler(show, pattern="^sub:"))
        app.add_handler(CallbackQueryHandler(back, pattern="^back$"))
        app.add_handler(CallbackQueryHandler(noop, pattern="^noop$"))
        app.add_handler(CallbackQueryHandler(admin, pattern="^admin$"))
        
        print("✅ البوت يعمل بنجاح!")
        print("📊 اضغط Ctrl+C للإيقاف")
        print("=" * 50)
        
        app.run_polling(drop_pending_updates=True, poll_interval=1)
        
    except Exception as e:
        print(f"❌ خطأ: {e}")

if __name__ == "__main__":
    main()