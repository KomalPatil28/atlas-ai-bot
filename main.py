from finance_service import get_market_news
from db import save_interest, save_company, save_time, get_user
from dotenv import load_dotenv
import os

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

from groq import Groq

# Load environment variables
load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Groq client
client = Groq(api_key=GROQ_API_KEY)

# ---------- START ----------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("📈 Finance", callback_data="finance")],
        [InlineKeyboardButton("💻 Technology", callback_data="tech")],
        [InlineKeyboardButton("🚀 Startups", callback_data="startups")],
        [InlineKeyboardButton("⚡ Skip for now", callback_data="skip")],
    ]

    text = (
        "👋 *Welcome to Atlas*\n\n"
        "Your AI assistant for markets, technology, and business.\n\n"
        "I help you stay informed without the noise by filtering what matters, explaining why it matters, and delivering concise actionable insights.\n\n"
        "*What would you like Atlas to focus on?*"
    )

    await update.message.reply_text(
        text,
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )

# ---------- BUTTON HANDLER ----------
async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id

    # ---------- FINANCE ----------
    if query.data == "finance":
        save_interest(user_id, "Finance")

        keyboard = [
            [InlineKeyboardButton("NVIDIA", callback_data="company_NVIDIA")],
            [InlineKeyboardButton("Tesla", callback_data="company_Tesla")],
            [InlineKeyboardButton("Apple", callback_data="company_Apple")],
            [InlineKeyboardButton("Indian Markets", callback_data="company_Indian Markets")],
            [InlineKeyboardButton("Crypto", callback_data="company_Crypto")],
        ]

        await query.edit_message_text(
            "📈 *Finance selected*\n\n"
            "Great. Which companies or markets do you follow most?\n\n"
            "This helps me personalize your briefings and prioritize the updates that matter most to you.",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(keyboard),
        )

    # ---------- TECHNOLOGY ----------
    elif query.data == "tech":
        save_interest(user_id, "Technology")

        await query.edit_message_text(
            "💻 *Technology selected*\n\n"
            "I’ll focus on AI, software, cloud, backend development, APIs, databases, and developer trends.\n\n"
            "Ask me anything related to technology, and I’ll keep the answer concise, practical, and useful.",
            parse_mode="Markdown",
        )

    # ---------- STARTUPS ----------
    elif query.data == "startups":
        save_interest(user_id, "Startups")

        await query.edit_message_text(
            "🚀 *Startups selected*\n\n"
            "I’ll focus on SaaS, product strategy, funding, growth, business models, and startup trends.\n\n"
            "Ask me anything related to startups or business, and I’ll help with clear and actionable insights.",
            parse_mode="Markdown",
        )

    # ---------- SKIP ----------
    elif query.data == "skip":
        await query.edit_message_text(
            "⚡ *You’re all set.*\n\n"
            "You can start chatting immediately.\n\n"
            "Ask me about markets, companies, technology, startups, productivity, or any topic you’d like help with.",
            parse_mode="Markdown",
        )

    # ---------- COMPANY ----------
    elif query.data.startswith("company_"):
        company = query.data.replace("company_", "")
        save_company(user_id, company)

        keyboard = [
            [InlineKeyboardButton("🌅 8 AM", callback_data="time_08:00")],
            [InlineKeyboardButton("☀️ 9 AM", callback_data="time_09:00")],
            [InlineKeyboardButton("🌙 7 PM", callback_data="time_19:00")],
        ]

        await query.edit_message_text(
            f"📌 *Following: {company}*\n\n"
            "When would you like your personalized daily briefing?",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(keyboard),
        )

    # ---------- TIME ----------
    elif query.data.startswith("time_"):
        briefing_time = query.data.replace("time_", "")
        save_time(user_id, briefing_time)

        user = get_user(user_id)

        await query.edit_message_text(
            "✅ *Atlas is ready*\n\n"
            f"📈 *Focus:* {user[0]}\n"
            f"🏢 *Following:* {user[1]}\n"
            f"⏰ *Briefing:* {user[2]}\n\n"
            "I’ll prioritize concise updates that are most relevant to your interests.\n\n"
            "Ask me anything related to your selected topics, and I’ll help with quick explanations, comparisons, summaries, and market insights.",
            parse_mode="Markdown",
        )

# ---------- AI CHAT ----------
async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_message = update.message.text

    try:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are Atlas, a premium Telegram AI assistant focused on finance, technology, business, and productivity. "
                        "Style: concise, professional, Telegram-friendly, short paragraphs and bullets, and always explain why information matters. "
                        "Rules: keep most replies under 120 words, avoid hype and speculation, do not provide investment, medical, or legal advice. "
                        "If real-time information is unavailable, provide a helpful market-style summary without inventing facts. "
                        "Sound like a knowledgeable analyst, not a generic chatbot."
                    ),
                },
                {"role": "user", "content": user_message},
            ],
            temperature=0.5,
            max_tokens=180,
        )

        reply = response.choices[0].message.content
        reply = reply.replace("**", "")
        reply = reply.replace("__", "")

    except Exception as e:
        reply = "⚠️ I had trouble generating a response. Please try again in a moment."
        print(e)

    await update.message.reply_text(reply)

# ---------- MARKET BRIEFING ----------
async def market_briefing(update: Update, context: ContextTypes.DEFAULT_TYPE):
    news = get_market_news()

    headlines = "\n".join([f"- {item['headline']}" for item in news])

    prompt = f"""
Create a premium Telegram market briefing from these headlines.

Format exactly like this:

📌 *Market Briefing*

*1. Short title*
What happened: ...
Why it matters: ...

*2. Short title*
What happened: ...
Why it matters: ...

*3. Short title*
What happened: ...
Why it matters: ...

Rules:
- Maximum 3 updates
- Keep total under 160 words
- Use short, crisp sentences
- Focus on the most important market-moving stories
- Avoid jargon and hype

Headlines:
{headlines}
"""

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
        max_tokens=220,
    )

    reply = response.choices[0].message.content

    await update.message.reply_text(reply, parse_mode="Markdown")

# ---------- PROFILE ----------
async def profile(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = get_user(update.effective_user.id)

    if not user:
        await update.message.reply_text(
            "No profile found. Use /start to set up Atlas."
        )
        return

    await update.message.reply_text(
        "👤 Your Atlas Profile\n\n"
        f"📈 Focus: {user[0]}\n"
        f"🏢 Following: {user[1]}\n"
        f"⏰ Briefing: {user[2]}"
    )

# ---------- HELP ----------
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🤖 Atlas Commands\n\n"
        "/start - Set up Atlas\n"
        "/briefing - Live market briefing\n"
        "/profile - View your preferences\n"
        "/help - Show this help message\n\n"
        "You can also ask questions naturally, such as:\n"
        "• Explain NVIDIA earnings\n"
        "• Compare Tesla and BYD\n"
        "• What should I watch this week?\n"
        "• Explain REST APIs in simple words"
    )

# ---------- MAIN ----------
def main():
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("briefing", market_briefing))
    app.add_handler(CommandHandler("profile", profile))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CallbackQueryHandler(button))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat))

    print("🚀 Atlas is running and listening for Telegram updates...")

    app.run_polling()

if __name__ == "__main__":
    main()