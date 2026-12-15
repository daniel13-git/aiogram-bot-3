from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message
from aiogram.fsm.context import FSMContext

from Forms.user import Form

router = Router()


@router.message(Command('start'))
async def start(message: Message, state: FSMContext):
    await message.answer(
        'Привет! Давай заполним анкету.\n'
        'Для начала введи своё имя (используй команду /help для помощи!):'
    )
    await state.set_state(Form.name)


@router.message(Command('cancel'))
async def cancel_form(message: Message, state: FSMContext):
    await state.clear()
    await message.answer('Заполнение анкеты отменено.')


@router.message(Command('help'))
async def help_from_form(message: Message):
    await message.answer(
        '1. При вводе имени ваше имя не может содержать специальные символы, кроме "-".'
        '\n2. При вводе возраста он не может содержать буквы или специальные символы.'
        '\n3. При вводе Email он должен содержать символы "@" и ".".'
        '\n4. Для отмены заполнения анкеты напишите команду /cancel'
    )


@router.message(Form.name, F.text)
async def process_name(message: Message, state: FSMContext):
    if not message.text.replace('-', '').isalpha():
        await message.answer('Имя не должно содержать специальные символы')
        return

    await state.update_data(name=message.text)
    await message.answer('Отлично!\nТеперь введи свой возраст:')
    await state.set_state(Form.age)


@router.message(Form.age, F.text)
async def process_age(message: Message, state: FSMContext):
    if not message.text.isdigit():
        await message.answer('Возраст должен быть числом')
        return

    if int(message.text) < 5 or int(message.text) > 60:
        await message.answer('Возрастное ограничение: 5-60 лет')
        return

    await state.update_data(age=message.text)
    await message.answer('Отлично!\nТеперь введи свой Email:')
    await state.set_state(Form.email)


@router.message(Form.email, F.text)
async def process_email(message: Message, state: FSMContext):
    email_text = message.text

    if '@' not in email_text or '.' not in email_text:
        await message.answer('Email введён неправильно')
        return

    await state.update_data(email=email_text)

    data = await state.get_data()

    name = data['name']
    age = data['age']
    email = data['email']

    await message.answer(
        f'Анкета готова!\n'
        f'Ваше имя: {name}\n'
        f'Ваш возраст: {age}\n'
        f'Ваш Email: {email}'
    )

    await state.clear()



