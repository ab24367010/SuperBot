from telegram import ChatPermissions, Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
import logging

# =========================
# Тохиргоо
# =========================
TOKEN = "8074263574:AAHZvEyl_YQD8wBkg64FpHRH439nLB9BzfI"   # <-- BotFather-с авсан токеноо оруул
LOG_CHAT_ID = -1002906494604  # <-- Админ log group ID
WELCOME_TOPIC_ID = 11
RULE_TOPIC_ID = 16

# =========================
# Logging тохиргоо
# =========================
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# =========================
# Туслах функц
# =========================
async def is_admin(update: Update, user_id: int) -> bool:
    """Зөвхөн админ хэрэглэгчид команд ажиллуулах эрхтэй болгоно"""
    chat_administrators = await update.effective_chat.get_administrators()
    admin_ids = [admin.user.id for admin in chat_administrators]
    return user_id in admin_ids

# =========================
# Командууд
# =========================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🚀 SuperBot ажиллаж байна!")

async def welcome(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Шинээр орсон гишүүдийг зөвхөн Welcome topic дотор угтах"""
    for member in update.message.new_chat_members:
        msg = f"👋 Сайн байна уу {member.first_name}! Группэд тавтай морил.\n\n❗️Дүрмийг мөрдөөрэй."
        await context.bot.send_message(
            chat_id=update.effective_chat.id,
            text=msg,
            message_thread_id=WELCOME_TOPIC_ID
        )
        await context.bot.send_message(
            LOG_CHAT_ID,
            f"📥 {member.first_name} группд нэгдлээ."
        )

async def rule(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Зөвхөн админ /rule гэж бичихэд rule topic-д дүрмийг харуулах"""
    user_id = update.message.from_user.id
    if not await is_admin(update, user_id):
        await update.message.delete()
        return

    msg = "⚠️ Дүрмүүд:\n\n1. Хүндэтгэлтэй харилцана.\n2. Спам бичихгүй.\n3. Бусад хэрэглэгчдийг доромжлохгүй.\n4. Бүх шийдвэр админд захирагдана."
    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text=msg,
        message_thread_id=RULE_TOPIC_ID
    )
    await update.message.delete()

async def ban(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update, update.message.from_user.id):
        await update.message.reply_text("⛔️ Энэ командыг зөвхөн админ ашиглаж чадна!")
        return
    if update.message.reply_to_message:
        user_id = update.message.reply_to_message.from_user.id
        await context.bot.ban_chat_member(update.effective_chat.id, user_id)
        await update.message.reply_text("🚫 Хэрэглэгчийг ban хийлээ.")
        await context.bot.send_message(LOG_CHAT_ID, f"🚫 {user_id} ban хийгдлээ.")
    else:
        await update.message.reply_text("Reply хийсэн хэрэглэгч байхгүй байна!")

async def unban(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update, update.message.from_user.id):
        await update.message.reply_text("⛔️ Зөвхөн админ!")
        return
    if context.args:
        user_id = int(context.args[0])
        await context.bot.unban_chat_member(update.effective_chat.id, user_id)
        await update.message.reply_text("✅ Хэрэглэгчийг unban хийлээ.")
        await context.bot.send_message(LOG_CHAT_ID, f"✅ {user_id} unban хийгдлээ.")
    else:
        await update.message.reply_text("Хэрэглэгчийн ID-г оруул!")

async def mute(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update, update.message.from_user.id):
        await update.message.reply_text("⛔️ Зөвхөн админ!")
        return
    if update.message.reply_to_message:
        user_id = update.message.reply_to_message.from_user.id
        await context.bot.restrict_chat_member(
            update.effective_chat.id,
            user_id,
            ChatPermissions(can_send_messages=False)
        )
        await update.message.reply_text("🔇 Хэрэглэгчийг mute хийлээ.")
        await context.bot.send_message(LOG_CHAT_ID, f"🔇 {user_id} mute хийгдлээ.")
    else:
        await update.message.reply_text("Reply хийсэн хэрэглэгч байхгүй байна!")

async def unmute(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update, update.message.from_user.id):
        await update.message.reply_text("⛔️ Зөвхөн админ!")
        return
    if update.message.reply_to_message:
        user_id = update.message.reply_to_message.from_user.id
        await context.bot.restrict_chat_member(
            update.effective_chat.id,
            user_id,
            ChatPermissions(
                can_send_messages=True,
                can_send_media_messages=True,
                can_send_other_messages=True,
                can_add_web_page_previews=True
            )
        )
        await update.message.reply_text("🔊 Хэрэглэгчийн mute-г цуцаллаа.")
        await context.bot.send_message(LOG_CHAT_ID, f"🔊 {user_id} unmute хийгдлээ.")
    else:
        await update.message.reply_text("Reply хийсэн хэрэглэгч байхгүй байна!")

# =========================
# Spam filter болон Topic хамгаалалт
# =========================
BAD_WORDS = ["sda", "http://", "sex", "casino", "bet", "xxx", "psda", "nude", "lalar", "glg", "gulug"]

async def filter_and_protect(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.lower()
    user_id = update.message.from_user.id

    # Админ бус хэрэглэгч rule болон welcome topic-д бичихийг устгах
    if update.message.message_thread_id in [RULE_TOPIC_ID, WELCOME_TOPIC_ID] and not await is_admin(update, user_id):
        await update.message.delete()
        await context.bot.send_message(LOG_CHAT_ID, f"🗑 Админ бус хэрэглэгч {update.message.from_user.first_name} topic-д бичсэн мессеж устгагдлаа.")
        return

    # Спам filter
    for bad in BAD_WORDS:
        if bad in text:
            try:
                await update.message.delete()
                await context.bot.send_message(LOG_CHAT_ID, f"🗑 Spam мессеж устгагдлаа: {update.message.from_user.first_name}")
            except:
                pass
            break

# =========================
# Auto-delete жишээ
# =========================
async def auto_delete(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if "test" in update.message.text.lower():
        await context.bot.delete_message(update.effective_chat.id, update.message.message_id)

# =========================
# Main
# =========================
def main():
    app = ApplicationBuilder().token(TOKEN).build()

    # Командууд
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("ban", ban))
    app.add_handler(CommandHandler("unban", unban))
    app.add_handler(CommandHandler("mute", mute))
    app.add_handler(CommandHandler("unmute", unmute))
    app.add_handler(CommandHandler("rule", rule))

    # Welcome
    app.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, welcome))

    # Spam filter болон topic хамгаалалт
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, filter_and_protect))

    # Auto-delete жишээ
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, auto_delete))

    app.run_polling()

if __name__ == "__main__":
    main()
