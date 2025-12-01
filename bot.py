import csv
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

# ضع هنا التوكن الذي حصلت عليه من BotFather
import os

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")

# هنا نخزن الأسئلة الشائعة بعد تحميلها من الملف
FAQ_DATA = []


def load_faq_from_csv(filepath: str = "faq.csv"):
    """
    تحميل بيانات الأسئلة الشائعة من ملف CSV إلى المتغير FAQ_DATA
    """
    global FAQ_DATA
    FAQ_DATA = []

    try:
        with open(filepath, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                raw_keywords = row.get("keywords", "")
                keywords = [
                    k.strip().lower()
                    for k in raw_keywords.split(";")
                    if k.strip()
                ]

                answer = (row.get("answer") or "").strip()
                category = (row.get("category") or "").strip()

                if not keywords or not answer:
                    continue

                FAQ_DATA.append(
                    {
                        "keywords": keywords,
                        "answer": answer,
                        "category": category,
                    }
                )

        print(f"تم تحميل {len(FAQ_DATA)} من الأسئلة الشائعة من الملف {filepath}.")

    except FileNotFoundError:
        print(f"تحذير: لم يتم العثور على الملف {filepath}. سيعمل البوت بدون FAQ.")
    except Exception as e:
        print("حدث خطأ أثناء قراءة ملف الأسئلة الشائعة:", e)


# دالة أمر /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    welcome_text = (
        "مرحباً بك، أنا البوت التجريبي للرد على استفساراتك.\n"
        "اكتب سؤالك عن الدورات، الاستشارات، الاستمارات، أو خدمات المركز وسأحاول مساعدتك."
    )
    await update.message.reply_text(welcome_text)


def build_reply(user_message: str) -> str:
    """
    اختيار الرد المناسب بناءً على ملف الأسئلة الشائعة.
    - نحسب درجة لكل صف: كم كلمة مفتاحية ظهرت في رسالة المستخدم؟
    - نختار الصف صاحب أعلى درجة (إن كانت > 0).
    """
    text = user_message.strip().lower()

    best_item = None
    best_score = 0

    for item in FAQ_DATA:
        score = 0
        for kw in item["keywords"]:
            if kw and kw in text:
                score += 1

        if score > best_score:
            best_score = score
            best_item = item

    if best_item is not None and best_score > 0:
        return best_item["answer"]

    return (
        "حالياً أعتمد على مجموعة من الأسئلة الشائعة المخزّنة لدي.\n"
        "حاول أن تذكر إن كان سؤالك عن: الدورات، الخدمات، الاستمارات، "
        "أو أرقام التواصل، وسأحاول مساعدتك."
    )


# دالة التعامل مع أي رسالة نصية من المستخدم
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message is None or update.message.text is None:
        return

    user_text = update.message.text
    reply_text = build_reply(user_text)
    await update.message.reply_text(reply_text)


def main():
    # تحميل الأسئلة الشائعة من الملف عند بدء التشغيل
    load_faq_from_csv("faq.csv")

    # بناء تطبيق البوت باستخدام التوكن
    app = ApplicationBuilder().token(TOKEN).build()

    # ربط أمر /start بالدالة start
    app.add_handler(CommandHandler("start", start))

    # ربط أي رسالة نصية (غير الأوامر) بالدالة handle_message
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("البوت يعمل الآن... اضغط Ctrl+C للإيقاف.")
    app.run_polling()


if __name__ == "__main__":
    main()
