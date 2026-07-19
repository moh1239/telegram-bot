import random
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

TOKEN = "8247017705:AAHqvONDlLNeG6enfBVTi-bGIevdzEIap0c"  # توکن رو از BotFather بگیر

bazi = ["sang", "kaghaz", "gheychi"]
emoji_ha = {"sang": "🪨", "kaghaz": "📄", "gheychi": "✂️"}

# دیکشنری برای ذخیره وضعیت بازی هر کاربر
bazi_ha = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """شروع بازی - نشون دادن منو"""
    keyboard = [
        [InlineKeyboardButton("🎮 شروع بازی جدید", callback_data="new_game")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        "🪨📄✂️ به بازی سنگ کاغذ قیچی خوش اومدی!\n"
        "برای شروع روی دکمه زیر کلیک کن:",
        reply_markup=reply_markup
    )

async def new_game(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """شروع بازی جدید - پرسیدن امتیاز هدف"""
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    
    # وضعیت اولیه کاربر
    bazi_ha[user_id] = {
        'step': 'get_point',  # مرحله: گرفتن امتیاز هدف
        'user_score': 0,
        'bot_score': 0,
        'target_point': 0
    }
    
    await query.edit_message_text(
        "🎯 چند امتیازی بازی کنیم؟\n"
        "یه عدد بفرست (مثلاً 3 یا 5):"
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """پردازش پیام‌های متنی"""
    user_id = update.message.from_user.id
    text = update.message.text
    
    # اگه کاربر توی مرحله گرفتن امتیاز هدف باشه
    if user_id in bazi_ha and bazi_ha[user_id]['step'] == 'get_point':
        try:
            point = int(text)
            if point < 1:
                await update.message.reply_text("❌ باید عدد مثبت باشه! دوباره بفرست:")
                return
            
            # ذخیره امتیاز هدف
            bazi_ha[user_id]['target_point'] = point
            bazi_ha[user_id]['step'] = 'playing'
            
            # نشون دادن دکمه‌های انتخاب
            await show_game_buttons(update, user_id)
            
        except ValueError:
            await update.message.reply_text("❌ لطفاً یه عدد صحیح بفرست!")

async def show_game_buttons(update_or_query, user_id):
    """نشون دادن دکمه‌های سنگ/کاغذ/قیچی"""
    keyboard = [
        [
            InlineKeyboardButton("🪨 سنگ", callback_data="0"),
            InlineKeyboardButton("📄 کاغذ", callback_data="1"),
            InlineKeyboardButton("✂️ قیچی", callback_data="2"),
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    game_data = bazi_ha[user_id]
    target = game_data['target_point']
    u_score = game_data['user_score']
    b_score = game_data['bot_score']
    
    text = (
        f"🎯 هدف: {target} امتیاز\n"
        f"👤 تو: {u_score} | 🤖 بات: {b_score}\n\n"
        f"انتخاب کن:"
    )
    
    # اگه update باشه (پیام جدید)
    if hasattr(update_or_query, 'message'):
        await update_or_query.message.reply_text(text, reply_markup=reply_markup)
    # اگه query باشه (ویرایش پیام)
    else:
        await update_or_query.edit_message_text(text, reply_markup=reply_markup)

async def play_round(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """یه دور بازی"""
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    
    # اگه کاربر توی حالت بازی نیست
    if user_id not in bazi_ha or bazi_ha[user_id]['step'] != 'playing':
        await query.edit_message_text("⚠️ بازی فعال نیست! /start رو بزن")
        return
    
    # انتخاب کاربر
    user_choice = int(query.data)
    bot_choice = random.randint(0, 2)
    
    # منطق بازی - دقیقاً مثل کد خودت
    game_data = bazi_ha[user_id]
    
    if user_choice == bot_choice:
        natije = "mosavi"
        message = "🤝 مساوی!"
    elif user_choice == 0 and bot_choice == 1:
        game_data['bot_score'] += 1
        natije = "bot"
        message = "🤖 بات برد این دور رو!"
    elif user_choice == 0 and bot_choice == 2:
        game_data['user_score'] += 1
        natije = "user"
        message = "🎉 تو بردی این دور رو!"
    elif user_choice == 1 and bot_choice == 0:
        game_data['user_score'] += 1
        natije = "user"
        message = "🎉 تو بردی این دور رو!"
    elif user_choice == 1 and bot_choice == 2:
        game_data['bot_score'] += 1
        natije = "bot"
        message = "🤖 بات برد این دور رو!"
    elif user_choice == 2 and bot_choice == 0:
        game_data['bot_score'] += 1
        natije = "bot"
        message = "🤖 بات برد این دور رو!"
    elif user_choice == 2 and bot_choice == 1:
        game_data['user_score'] += 1
        natije = "user"
        message = "🎉 تو بردی این دور رو!"
    
    # نمایش نتیجه این دور
    user_emoji = emoji_ha[bazi[user_choice]]
    bot_emoji = emoji_ha[bazi[bot_choice]]
    
    result_text = (
        f"👤 تو: {user_emoji} | 🤖 بات: {bot_emoji}\n"
        f"{message}\n"
    )
    
    # بررسی پایان بازی
    if game_data['user_score'] >= game_data['target_point']:
        # کاربر برنده شده
        await query.edit_message_text(
            result_text + 
            f"\n🎉🎉🎉 تبریک! تو برنده شدی!\n"
            f"نتیجه نهایی: 👤 {game_data['user_score']} - {game_data['bot_score']} 🤖\n\n"
            f"برای بازی دوباره /start رو بزن"
        )
        del bazi_ha[user_id]  # پاک کردن وضعیت کاربر
        
    elif game_data['bot_score'] >= game_data['target_point']:
        # بات برنده شده
        await query.edit_message_text(
            result_text + 
            f"\n🤖🤖🤖 بات برنده شد!\n"
            f"نتیجه نهایی: 👤 {game_data['user_score']} - {game_data['bot_score']} 🤖\n\n"
            f"برای بازی دوباره /start رو بزن"
        )
        del bazi_ha[user_id]  # پاک کردن وضعیت کاربر
        
    else:
        # بازی ادامه داره - نشون دادن دکمه‌های جدید
        await query.edit_message_text(result_text)
        await show_game_buttons(query, user_id)

def main():
    """اجرای ربات"""
    app = Application.builder().token(TOKEN).build()
    
    # هندلرها
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(new_game, pattern="new_game"))
    app.add_handler(CallbackQueryHandler(play_round, pattern="^(0|1|2)$"))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    print("🤖 ربات سنگ کاغذ قیچی آماده‌س!")
    app.run_polling()

if __name__ == "__main__":
    main()