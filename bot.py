from aiogram import Bot, Dispatcher, executor, types
from db import Session, User, Subscription

TOKEN = "اینجا_توکن_بات_خودت"
bot = Bot(token=TOKEN)
dp = Dispatcher(bot)

PLANS = {
    "basic": {"name":"۳۰ گیگ – ۳۰ روز", "gb":30, "price":"300,000"},
    "pro": {"name":"۶۰ گیگ – ۳۰ روز", "gb":60, "price":"500,000"}
}

@dp.message_handler(commands=["start"])
async def start(msg: types.Message):
    s = Session()
    if not s.query(User).filter_by(tg_id=str(msg.from_user.id)).first():
        s.add(User(tg_id=str(msg.from_user.id)))
        s.commit()
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.add("خرید اشتراک","وضعیت اشتراک")
    await msg.answer("به سرویس خوش آمدی.", reply_markup=kb)

@dp.message_handler(lambda m: m.text=="خرید اشتراک")
async def buy(msg: types.Message):
    text="پلن‌ها:\n"
    for k,v in PLANS.items():
        text+=f"{k} – {v['name']} – {v['price']} تومان\n"
    text+="\nکد پلن را بفرست."
    await msg.answer(text)

@dp.message_handler(lambda m: m.text in PLANS)
async def invoice(msg: types.Message):
    p=PLANS[msg.text]
    await msg.answer(
        f"پلن {p['name']}\n"
        f"مبلغ: {p['price']}\n\n"
        "پرداخت به کارت:\n"
        "6037-XXXX-XXXX-XXXX\n"
        "بعد از پرداخت کلمه «پرداخت شد» را بفرست."
    )

@dp.message_handler(lambda m: m.text=="پرداخت شد")
async def paid(msg: types.Message):
    s=Session()
    s.add(Subscription(
        tg_id=str(msg.from_user.id),
        plan="basic",
        remaining_gb=30
    ))
    s.commit()
    await msg.answer("اشتراک فعال شد 🎉")

@dp.message_handler(lambda m: m.text=="وضعیت اشتراک")
async def status(msg: types.Message):
    s=Session()
    sub=s.query(Subscription).filter_by(tg_id=str(msg.from_user.id)).first()
    if not sub:
        await msg.answer("اشتراک فعالی نداری.")
    else:
        await msg.answer(f"پلن: {sub.plan}\nباقی‌مانده: {sub.remaining_gb} گیگ")

executor.start_polling(dp)
