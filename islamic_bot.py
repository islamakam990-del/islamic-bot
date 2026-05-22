import os
import logging
import random
import requests
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler, CallbackQueryHandler,
    filters, ContextTypes
)

# Bot Token
TOKEN = os.environ.get("TOKEN", "8122799222:AAF3QDYkhIDfHLjIOjZB8ONXL6kMwdQrCKE")

# Logging
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(name)

# ئایەتەکان
AYAT = [
    "﴿إِنَّ مَعَ الْعُسْرِ يُسْرًا﴾ - ئینشراح: ٦\nبە راستی لەگەڵ سەختی ئاسانی هەیە.",
    "﴿وَمَن يَتَوَكَّلْ عَلَى اللَّهِ فَهُوَ حَسْبُهُ﴾ - تەلاق: ٣\nهەر کەسێک بە خودا پشت ببەستێت، ئەو بەسیەتی.",
    "﴿وَاصْبِرُوا إِنَّ اللَّهَ مَعَ الصَّابِرِينَ﴾ - ئەنفال: ٤٦\nسەبر بکەن، بە راستی خودا لەگەڵ سەبرکەرانەیە.",
    "﴿فَاذْكُرُونِي أَذْكُرْكُمْ﴾ - بەقەرە: ١٥٢\nبمیانەوە تا من ئێوەش بمینەوە.",
    "﴿وَهُوَ مَعَكُمْ أَيْنَ مَا كُنتُمْ﴾ - حەدید: ٤\nئەو لەگەڵتانەیە لەهەر شوێنێک بن.",
    "﴿إِنَّ اللَّهَ لَا يُضِيعُ أَجْرَ الْمُحْسِنِينَ﴾ - تەوبە: ١٢٠\nخودا کێشی نیکۆکاران لەناودەبات.",
    "﴿وَلَا تَيْأَسُوا مِن رَّوْحِ اللَّهِ﴾ - یوسف: ٨٧\nلە ئارامشی خودا ئومێد مەبڕن.",
    "﴿رَبَّنَا آتِنَا فِي الدُّنْيَا حَسَنَةً وَفِي الْآخِرَةِ حَسَنَةً﴾ - بەقەرە: ٢٠١\nخودایە لە دنیا و ئاخرەتدا چاکەمان بدەرێ.",
]

# دعاکان
DUAS = [
    "🤲 دعای بەیانی:\n«اللهم بك أصبحنا وبك أمسينا وبك نحيا وبك نموت وإليك النشور»\nخودایە بە تۆ بەیانمان کرد، بە تۆ ئێوارەمان کرد، بە تۆ دەژین و بە تۆ دەمرین.",
    "🤲 دعای ئێوارەی:\n«اللهم بك أمسينا وبك أصبحنا وبك نحيا وبك نموت وإليك المصير»\nخودایە بە تۆ ئێوارەمان کرد و بە تۆ بەیانمان دەکات.",
    "🤲 دعای پێش نان خواردن:\n«بسم الله وعلى بركة الله»\nبە ناوی خودا و بە بەرەکەتی خودا.",
    "🤲 دعای دوای نان خواردن:\n«الحمد لله الذي أطعمنا وسقانا وجعلنا مسلمين»\nسوپاس خودایێک کە خواردنمانی دا و مسولمانمان کرد.",
    "🤲 دعای خەو:\n«اللهم باسمك أموت وأحيا»\nخودایە بە ناوت دەمرم و دەژمەوە.",
    "🤲 دعای سەفەر:\n«سبحان الذي سخر لنا هذا وما كنا له مقرنين»\nپیرۆزی خودایێک کە ئەمەی بۆمان ئەمریکرد.",
    "🤲 دعای قەرز:\n«اللهم اكفني بحلالك عن حرامك وأغنني بفضلك عمن سواك»\nخودایە بە حەڵاڵەکەت بم بەسێتەوە لە حەرامەکەت.",
]

# ئەحادیس
HADITHS = [
    "📖 حەدیس:\n«المسلم من سلم المسلمون من لسانه ويده»\nمسولمان ئەوەیە کە مسولمانەکانی تر لە زمان و دەستی ئامانی بن.\n— بوخاری",
    "📖 حەدیس:\n«خيركم من تعلم القرآن وعلمه»\nباشترینتان ئەوەیە کە قورئان فێربێت و فێری کەسانی تر بکات.\n— بوخاری",
    "📖 حەدیس:\n«الدين النصيحة»\nئاینەکە نەسیحەتکردنە.\n— مسلم",
    "📖 حەدیس:\n«من صلى الفجر في جماعة فكأنما قام الليل كله»\nهەر کەسێک نوێژی بەیانی بە جەماعەت بکات وەک ئەوەیە کە تەواوی شەوی بیستاوە.\n— مسلم",
    "📖 حەدیس:\n«البر حسن الخلق»\nچاکەکاری خۆشخوی خوازیەتی.\n— مسلم",
    "📖 حەدیس:\n«تبسمك في وجه أخيك صدقة»\nپێکەنینت بەردەم برایەکەت سەدەقەیەکە.\n— تەرمەزی",
]

# ئەسمائی خودا
ALLAH_NAMES = [
    "🌟 ئەمڕۆی ناوی خودا:\nالرحمن - ئەر-ڕەحمان\nبەخشندەی مەزن — ئەوەی کە ڕەحمەتی بۆ هەموو خەڵکی دنیایە.",
    "🌟 ئەمڕۆی ناوی خودا:\nالرحيم - ئەر-ڕەحیم\nبەخشندەی تایبەت — ئەوەی کە ڕەحمەتی بۆ باوەڕداران بەتایبەتییەتی.",
    "🌟 ئەمڕۆی ناوی خودا:\nالملك - ئەل-مەلیک\nپاشا — دەسەڵاتدارەی هەموو شتێک.",
    "🌟 ئەمڕۆی ناوی خودا:\nالقدوس - ئەل-قودووس\nپیرۆز — دوور لە هەموو کەموکووری.",
    "🌟 ئەمڕۆی ناوی خودا:\nالسلام - ئەس-سەلام\nئاشتی — ئەوەی کە سەلامەتی دەبەخشێت.",
    "🌟 ئەمڕۆی ناوی خودا:\nالغفور - ئەل-غەفور\nئەوەی کە زۆر لێدەبەخشێت — تەواوی گوناه دەبەخشێت.",
    "🌟 ئەمڕۆی ناوی خودا:\nالرزاق - ئەر-ڕەززاق\nڕووزیدەر — ڕووزی هەموو مەخلووقێک دەداتە.",
]

# پرسیارە باوەکان
FAQ = {
    "نوێژ": "🕌 نوێژ (صلاة)\n\nنوێژ ستوونی دووەمی ئیسلامە.\nکاتەکانی:\n• بەیانی: دوای سپێدەدان تا سەرهەڵدانی خور\n• نیوەرۆ: دوای نیوەرۆ تا مرووی مرووی بوون\n• عەسر: تا خوارەوەی خور\n• ئێواران: دوای خوارەوەی خور تا نەمانی سووری سووری\n• عیشا: تا نیوەشەو",
[5/21/2026 6:16 PM] إِلْيَاسَ: "ڕۆژوو": "🌙 ڕۆژوو (صوم)\n\nڕۆژووی رەمەزان فەرزە لە سەر هەموو مسولمانێکی گەورە.\nڕووکەشەی ڕۆژوو:\n• لە سپێدەدان تا خوارەوەی خور\n• خواردن، خواردنەوە و چڕبوون حەرامە\n• نیەت گرنگە",
    "زەکات": "💰 زەکات\n\nزەکات ستوونی سێیەمی ئیسلامە.\n• نیسابی زەکات: ٨٥ گرام زێڕ\n• ڕێژەی زەکات: ٪٢.٥ لە کاتی ساڵ تەواو بێت",
    "حەج": "🕋 حەج\n\nحەج ستوونی پێنجەمی ئیسلامە.\n• فەرزی کەسانێکە کە تووانایان هەیە\n• کاتی حەج: ماوەی حەج (٨-١٣ی زولحیججە)\n• فریزەکانی: ئیحرام، وووقووف بە عەرەفات، تەوافی کعبە",
}


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("📖 ئایەتی قورئان", callback_data='ayah'),
         InlineKeyboardButton("🤲 دعا", callback_data='dua')],
        [InlineKeyboardButton("📚 حەدیس", callback_data='hadith'),
         InlineKeyboardButton("🌟 ناوەکانی خودا", callback_data='names')],
        [InlineKeyboardButton("❓ پرسیاری ئاینی", callback_data='faq'),
         InlineKeyboardButton("🕌 کاتی نوێژ", callback_data='prayer_times')],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        "☪️ *بەخێربێیت بۆ بۆتی ئاینی* ☪️\n\n"
        "ئەم بۆتە یارمەتیت دەدات بۆ:\n"
        "• خوێندنەوەی ئایەتی قورئان\n"
        "• فێربوونی دعاکان\n"
        "• ئەحادیسی پێغەمبەر ﷺ\n"
        "• پرسیاری ئاینی\n\n"
        "یەکێک هەڵبژێرە:",
        parse_mode='Markdown',
        reply_markup=reply_markup
    )


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    data = query.data

    if data == 'ayah':
        ayah = random.choice(AYAT)
        keyboard = [[InlineKeyboardButton("🔄 ئایەتی تر", callback_data='ayah'),
                     InlineKeyboardButton("🔙 گەڕانەوە", callback_data='back')]]
        await query.edit_message_text(
            f"📖 *ئایەتی ئەمڕۆ*\n\n{ayah}",
            parse_mode='Markdown',
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    elif data == 'dua':
        dua = random.choice(DUAS)
        keyboard = [[InlineKeyboardButton("🔄 دعای تر", callback_data='dua'),
                     InlineKeyboardButton("🔙 گەڕانەوە", callback_data='back')]]
        await query.edit_message_text(
            f"*دعا*\n\n{dua}",
            parse_mode='Markdown',
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    elif data == 'hadith':
        hadith = random.choice(HADITHS)
        keyboard = [[InlineKeyboardButton("🔄 حەدیسی تر", callback_data='hadith'),
                     InlineKeyboardButton("🔙 گەڕانەوە", callback_data='back')]]
        await query.edit_message_text(
            f"*حەدیس*\n\n{hadith}",
            parse_mode='Markdown',
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    elif data == 'names':
        name = random.choice(ALLAH_NAMES)
        keyboard = [[InlineKeyboardButton("🔄 ناوی تر", callback_data='names'),
                     InlineKeyboardButton("🔙 گەڕانەوە", callback_data='back')]]
        await query.edit_message_text(
            f"*ئەسمائوڵ حوسنا*\n\n{name}",
            parse_mode='Markdown',
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    elif data == 'faq':
        keyboard = [
            [InlineKeyboardButton("🕌 نوێژ", callback_data='faq_نوێژ')],
            [InlineKeyboardButton("🌙 ڕۆژوو", callback_data='faq_ڕۆژوو')],
            [InlineKeyboardButton("💰 زەکات", callback_data='faq_زەکات')],
            [InlineKeyboardButton("🕋 حەج", callback_data='faq_حەج')],
            [InlineKeyboardButton("🔙 گەڕانەوە", callback_data='back')],
        ]
        await query.edit_message_text(
            "❓ *پرسیاری ئاینی*\n\nکامیان دەتەوێت بزانی؟",
            parse_mode='Markdown',
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
[5/21/2026 6:16 PM] إِلْيَاسَ: elif data.startswith('faq_'):
        topic = data.replace('faq_', '')
        if topic in FAQ:
            keyboard = [[InlineKeyboardButton("🔙 گەڕانەوە", callback_data='faq')]]
            await query.edit_message_text(
                FAQ[topic],
                parse_mode='Markdown',
                reply_markup=InlineKeyboardMarkup(keyboard)
            )

    elif data == 'prayer_times':
        await query.edit_message_text(
            "🕌 *کاتەکانی نوێژ*\n\n"
            "بۆ زانینی کاتی نوێژی شاری خۆت،\n"
            "ناوی شارەکەت بنووسە:\n\n"
            "نموونە: *کاتی نوێژ هەولێر*",
            parse_mode='Markdown',
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 گەڕانەوە", callback_data='back')]])
        )

    elif data == 'back':
        keyboard = [
            [InlineKeyboardButton("📖 ئایەتی قورئان", callback_data='ayah'),
             InlineKeyboardButton("🤲 دعا", callback_data='dua')],
            [InlineKeyboardButton("📚 حەدیس", callback_data='hadith'),
             InlineKeyboardButton("🌟 ناوەکانی خودا", callback_data='names')],
            [InlineKeyboardButton("❓ پرسیاری ئاینی", callback_data='faq'),
             InlineKeyboardButton("🕌 کاتی نوێژ", callback_data='prayer_times')],
        ]
        await query.edit_message_text(
            "☪️ *بەخێربێیت بۆ بۆتی ئاینی* ☪️\n\n"
            "یەکێک هەڵبژێرە:",
            parse_mode='Markdown',
            reply_markup=InlineKeyboardMarkup(keyboard)
        )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.lower()

    if 'کاتی نوێژ' in text or 'وقت نماز' in text or 'prayer time' in text.lower():
        city = text.replace('کاتی نوێژ', '').replace('وقت نماز', '').strip()
        if city:
            await update.message.reply_text(
                f"🕌 بۆ زانینی کاتی نوێژی {city}،\n"
                f"تکایە سایتی https://www.islamicfinder.org بەکاربێنە\n"
                f"یان ئەپی «Muslim Pro» دابەزێنە."
            )
        else:
            await update.message.reply_text("تکایە ناوی شارەکەت بنووسە. نموونە: کاتی نوێژ هەولێر")
        return

    # AI-powered response using Claude
    try:
        response = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers={"Content-Type": "application/json"},
            json={
                "model": "claude-sonnet-4-20250514",
                "max_tokens": 500,
                "system": "تۆ بۆتێکی ئاینی کوردی ئیسلامییەتی. وەڵامی پرسیارە ئاینیەکان بدەرەوە بە زمانی کوردی (سۆرانی). کورت و ئاشکرا بە. ئەگەر پرسیار ئاینی نەبێت، بڵێ 'تەنها پرسیاری ئاینی وەڵامی دەدەمەوە'.",
                "messages": [{"role": "user", "content": text}]
            }
        )
        data = response.json()
        answer = data['content'][0]['text']
        await update.message.reply_text(f"☪️ {answer}")
    except Exception as e:
        await update.message.reply_text(
            "🤲 *سوبحان اللە*\n\n"
            "بۆ زانیاری زیاتر، /start بنووسە و هەڵبژارەکانت ببینە.",
            parse_mode='Markdown'
        )


async def ayah_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    ayah = random.choice(AYAT)
    await update.message.reply_text(f"📖 *ئایەتی ئەمڕۆ*\n\n{ayah}", parse_mode='Markdown')


async def dua_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    dua = random.choice(DUAS)
    await update.message.reply_text(f"*دعا*\n\n{dua}", parse_mode='Markdown')


async def hadith_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    hadith = random.choice(HADITHS)
    await update.message.reply_text(f"*حەدیس*\n\n{hadith}", parse_mode='Markdown')


def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
[5/21/2026 6:16 PM] إِلْيَاسَ: app.add_handler(CommandHandler("ayah", ayah_command))
    app.add_handler(CommandHandler("dua", dua_command))
    app.add_handler(CommandHandler("hadith", hadith_command))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("✅ بۆتەکە دەستی پێکرد!")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if name == 'main':
    main()
