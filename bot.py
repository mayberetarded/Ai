import telebot, openai
from requests import get
from googletrans import Translator
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

b = telebot.TeleBot("7569852061:AAEjueYfLpZRjj2pL02vCne_okDq-Y2mBVU")
openai.api_key = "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"
t = Translator()

user_data = {} 

def aibot(txt):
    ers = get(f'https://seedaiv1.vercel.app/?q={txt}')
    try:
        ers.raise_for_status()
        return ers.json().get('resp', 'An error occurred.')
    except Exception:
        return 'An error occurred.'


def imgfind(txt):
    r = get(f'https://pixabay.com/api/?key=36545097-d5df6c20dfd41fe6ace3f8fa0&per_page=50&q={txt}&image_type=photo')
    if r.status_code == 200:
        js = r.json()
        return [i['largeImageURL'] for i in js.get('hits', [])]
    return []

def mrkpX(chat_id, index, total, query):
    kb = InlineKeyboardMarkup()
    row = []
    if index > 0:
        row.append(InlineKeyboardButton("⬅️ Prev", callback_data=f"{chat_id}|prev|{query}|{index-1}"))
    if index < total - 1:
        row.append(InlineKeyboardButton("Next ➡️", callback_data=f"{chat_id}|next|{query}|{index+1}"))
    kb.row(*row)
    kb.add(InlineKeyboardButton("⬇️ Download", callback_data=f"{chat_id}|dl|{query}|{index}"))
    return kb

@b.message_handler(commands=['start'])
def st(m):
    w = ("hello there..!\n\n"
         "verified translator,I fetch Pinterest media 📌, "
         "womp.\n\n"
         "Use:\n"
         "/tr lang_code text — translate\n"
         "/pins text — find images\n"
         "/ai text — chat with AI")
    b.reply_to(m, w)


@b.message_handler(commands=['tr'])
def tr(m):
    p = m.text.split()
    if len(p) < 3:
        b.reply_to(m, "Usage: /tr <lang> <text>")
        return
    g = p[1]
    x = ' '.join(p[2:])
    y = t.translate(x, dest=g).text
    b.reply_to(m, y)


@b.message_handler(commands=['pins'])
def pins(m):
    q = ' '.join(m.text.split()[1:])
    if not q:
        b.reply_to(m, "Usage: /pins <keyword>")
        return

    imgs = imgfind(q)
    if not imgs:
        b.reply_to(m, "No images found 😕")
        return

    chat_id = str(m.chat.id)
    user_data.setdefault(chat_id, {})
    user_data[chat_id][q] = imgs

    b.send_photo(m.chat.id, imgs[0], reply_markup=mrkpX(chat_id, 0, len(imgs), q))


@b.message_handler(commands=['ai'])
def ai(m):
    """x = ' '.join(m.text.split()[1:]) 
    r = openai.ChatCompletion.create(model="gpt-3.5-turbo",messages=[{"role":"user","content":x}]) 
    y = r.choices[0].message.content"""
    #=====================================#
    x = ' '.join(m.text.split()[1:])
    y = aibot(x)             # If you need to use chatgpt, comment these two lines and uncomment above lines.
    #=====================================#
    b.reply_to(m, y)


@b.callback_query_handler(func=lambda c: True)
def cb(c):
    chat_id, act, q, i = c.data.split('|')
    i = int(i)

    imgs = user_data.get(chat_id, {}).get(q, [])
    if not imgs:
        b.answer_callback_query(c.id, "No data found.")
        return

    if act in ['next', 'prev']:
        b.edit_message_media(
            media=telebot.types.InputMediaPhoto(imgs[i]),
            chat_id=c.message.chat.id,
            message_id=c.message.message_id,
            reply_markup=mrkpX(chat_id, i, len(imgs), q)
        )
    elif act == 'dl':
        img = get(imgs[i])
        b.send_document(c.message.chat.id, (f'{q}_{i+1}.jpg', img.content))
        b.answer_callback_query(c.id, "📎 Image sent as document")

try:
    print('working ;)')
    b.infinity_polling()
except KeyboardInterrupt:
    print('stopped!')


# pip install googletrans==4.0.0-rc1
# pip install pyTelegramBotAPI
# pip install openai==0.28
# pip install requests




#============================#
#==== Mayberetarded.t.me ====#
#============================#