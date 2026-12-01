import os, json, logging
from telegram import Update, ReplyKeyboardMarkup, ReactionTypeEmoji
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters

logging.basicConfig(level=logging.INFO)
TOKEN=os.getenv("BOT_TOKEN")
DATA="settings.json"
MENU=ReplyKeyboardMarkup([["🔗 CONNECT CHANNEL"],["➕ ADD REACTION"]],resize_keyboard=True)

def load():
    try:
        with open(DATA) as f: return json.load(f)
    except: return {}
def save(d):
    with open(DATA,"w") as f: json.dump(d,f)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Welcome! Connect your channel, then choose a reaction.", reply_markup=MENU)

async def handle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg=update.message
    user=str(msg.from_user.id)
    settings=load()
    if msg.text=="🔗 CONNECT CHANNEL":
        context.user_data["await_channel"]=True
        await msg.reply_text("Send your channel username (e.g. @mychannel) or numeric channel ID. Make sure this bot is an administrator with permission to manage reactions.")
        return
    if msg.text=="➕ ADD REACTION":
        context.user_data["await_emoji"]=True
        await msg.reply_text("Send one emoji to use for new channel posts (e.g. ❤️ or 🔥).")
        return
    if context.user_data.pop("await_channel",False):
        settings[user]=settings.get(user,{})
        settings[user]["channel"]=msg.text.strip()
        save(settings)
        await msg.reply_text("Channel saved. Ensure the bot is admin there and has Manage Reactions permission.",reply_markup=MENU)
        return
    if context.user_data.pop("await_emoji",False):
        settings[user]=settings.get(user,{})
        settings[user]["emoji"]=msg.text.strip()
        save(settings)
        await msg.reply_text("Reaction saved for your connected channel.",reply_markup=MENU)
        return
    await msg.reply_text("Use the menu buttons below.",reply_markup=MENU)

async def channel_post(update: Update, context: ContextTypes.DEFAULT_TYPE):
    post=update.channel_post
    settings=load()
    channel=str(post.chat.id)
    for owner, s in settings.items():
        configured=str(s.get("channel","")).strip()
        if configured==channel or configured==("@"+post.chat.username if post.chat.username else ""):
            emoji=s.get("emoji","❤️")
            try:
                await context.bot.set_message_reaction(chat_id=post.chat.id,message_id=post.message_id,reaction=[ReactionTypeEmoji(emoji=emoji)])
            except Exception as e:
                logging.warning("Reaction failed: %s",e)

def main():
    if not TOKEN:
        raise RuntimeError("Set BOT_TOKEN environment variable.")
    app=Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start",start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND,handle))
    app.add_handler(MessageHandler(filters.UpdateType.CHANNEL_POST,channel_post))
    app.run_polling(allowed_updates=["message","channel_post"])

if __name__=="__main__":
    import asyncio
    asyncio.run(main())
