from telegram.ext import Updater, CommandHandler, MessageHandler, Filters, CallbackContext
from telegram import ChatPermissions, Update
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
def is_admin(update: Update, user_id: int):
    """Зөвхөн админ хэрэглэгчид команд ажиллуулах эрхтэй болгоно"""
    chat_administrators = update.effective_chat.get_administrators()
    admin_ids = [admin.user.id for admin in chat_administrators]
    return user_id in admin_ids

# =========================
# Командууд
# =========================
def start(update: Update, context: CallbackContext):
    update.message.reply_text("🚀 SuperBot ажиллаж байна!")

def welcome(update: Update, context: CallbackContext):
    """Шинээр орсон гишүүдийг зөвхөн Welcome topic дотор угтах"""
    for member in update.message.new_chat_members:
        msg = f"👋 Сайн байна уу {member.first_name}! Группэд тавтай морил.\n\n❗️Дүрмийг мөрдөөрэй."
        
        # Welcome topic руу илгээх
        context.bot.send_message(
            chat_id=update.effective_chat.id,
            text=msg,
            message_thread_id=WELCOME_TOPIC_ID
        )

        # Лог руу мэдээлэл
        context.bot.send_message(
            LOG_CHAT_ID,
            f"📥 {member.first_name} группд нэгдлээ."
        )

def rule(update: Update, context: CallbackContext):
    """Зөвхөн админ /rule гэж бичихэд rule topic-д дүрмийг харуулах"""
    user_id = update.message.from_user.id
    if not is_admin(update, user_id):
        return update.message.delete()  # Админ бус хэрэглэгч устгах

    msg = "⚠️ Дүрмүүд:\n\n1. Хүндэтгэлтэй харилцана.\n2. Спам бичихгүй.\n3. Бусад хэрэглэгчдийг доромжлохгүй.\n4. Бүх шийдвэр админд захирагдана."
    context.bot.send_message(
        chat_id=update.effective_chat.id,
        text=msg,
        message_thread_id=RULE_TOPIC_ID
    )
    update.message.delete()  # Комманд бичигдсэн мессежийг устгах

def ban(update: Update, context: CallbackContext):
    """Хэрэглэгчийг бан хийх"""
    if not is_admin(update, update.message.from_user.id):
        return update.message.reply_text("⛔️ Энэ командыг зөвхөн админ ашиглаж чадна!")
    if update.message.reply_to_message:
        user_id = update.message.reply_to_message.from_user.id
        context.bot.kick_chat_member(update.effective_chat.id, user_id)
        update.message.reply_text("🚫 Хэрэглэгчийг ban хийлээ.")
        context.bot.send_message(LOG_CHAT_ID, f"🚫 {user_id} ban хийгдлээ.")
    else:
        update.message.reply_text("Reply хийсэн хэрэглэгч байхгүй байна!")

def unban(update: Update, context: CallbackContext):
    """Ban-г цуцлах"""
    if not is_admin(update, update.message.from_user.id):
        return update.message.reply_text("⛔️ Зөвхөн админ!")
    if context.args:
        user_id = context.args[0]
        context.bot.unban_chat_member(update.effective_chat.id, user_id)
        update.message.reply_text("✅ Хэрэглэгчийг unban хийлээ.")
        context.bot.send_message(LOG_CHAT_ID, f"✅ {user_id} unban хийгдлээ.")
    else:
        update.message.reply_text("Хэрэглэгчийн ID-г оруул!")

def mute(update: Update, context: CallbackContext):
    """Mute хийх"""
    if not is_admin(update, update.message.from_user.id):
        return update.message.reply_text("⛔️ Зөвхөн админ!")
    if update.message.reply_to_message:
        user_id = update.message.reply_to_message.from_user.id
        context.bot.restrict_chat_member(
            update.effective_chat.id,
            user_id,
            ChatPermissions(can_send_messages=False)
        )
        update.message.reply_text("🔇 Хэрэглэгчийг mute хийлээ.")
        context.bot.send_message(LOG_CHAT_ID, f"🔇 {user_id} mute хийгдлээ.")
    else:
        update.message.reply_text("Reply хийсэн хэрэглэгч байхгүй байна!")

def unmute(update: Update, context: CallbackContext):
    """Mute-г цуцлах"""
    if not is_admin(update, update.message.from_user.id):
        return update.message.reply_text("⛔️ Зөвхөн админ!")
    if update.message.reply_to_message:
        user_id = update.message.reply_to_message.from_user.id
        context.bot.restrict_chat_member(
            update.effective_chat.id,
            user_id,
            ChatPermissions(
                can_send_messages=True,
                can_send_media_messages=True,
                can_send_other_messages=True,
                can_add_web_page_previews=True
            )
        )
        update.message.reply_text("🔊 Хэрэглэгчийн mute-г цуцаллаа.")
        context.bot.send_message(LOG_CHAT_ID, f"🔊 {user_id} unmute хийгдлээ.")
    else:
        update.message.reply_text("Reply хийсэн хэрэглэгч байхгүй байна!")

# =========================
# Spam filter болон Topic хамгаалалт
# =========================
BAD_WORDS = ["sda", "http://", "sex", "casino", "bet", "xxx", "psda", "nude", "lalar", "glg", "gulug"]

def filter_and_protect(update: Update, context: CallbackContext):
    text = update.message.text.lower()
    user_id = update.message.from_user.id

    # Админ бус хэрэглэгч rule болон welcome topic-д бичихийг устгах
    if update.message.message_thread_id in [RULE_TOPIC_ID, WELCOME_TOPIC_ID] and not is_admin(update, user_id):
        update.message.delete()
        context.bot.send_message(LOG_CHAT_ID, f"🗑 Админ бус хэрэглэгч {update.message.from_user.first_name} topic-д бичсэн мессеж устгагдлаа.")
        return

    # Спам filter
    for bad in BAD_WORDS:
        if bad in text:
            try:
                update.message.delete()
                context.bot.send_message(LOG_CHAT_ID, f"🗑 Spam мессеж устгагдлаа: {update.message.from_user.first_name}")
            except:
                pass
            break

# =========================
# Auto-delete жишээ
# =========================
def auto_delete(update: Update, context: CallbackContext):
    if "test" in update.message.text.lower():
        context.bot.delete_message(update.effective_chat.id, update.message.message_id)

# =========================
# Main
# =========================
def main():
    updater = Updater(TOKEN, use_context=True)
    dp = updater.dispatcher

    # Командууд
    dp.add_handler(CommandHandler("start", start))
    dp.add_handler(CommandHandler("ban", ban))
    dp.add_handler(CommandHandler("unban", unban))
    dp.add_handler(CommandHandler("mute", mute))
    dp.add_handler(CommandHandler("unmute", unmute))
    dp.add_handler(CommandHandler("rule", rule))

    # Welcome
    dp.add_handler(MessageHandler(Filters.status_update.new_chat_members, welcome))

    # Spam filter болон topic хамгаалалт
    dp.add_handler(MessageHandler(Filters.text & ~Filters.command, filter_and_protect))

    # Auto-delete жишээ
    dp.add_handler(MessageHandler(Filters.text & ~Filters.command, auto_delete))

    updater.start_polling()
    updater.idle()

if __name__ == "__main__":
    main()
