import json
import random
import vk_api
from vk_api.longpoll import VkLongPoll, VkEventType
from apiforbot import TOKEN

vk_session = vk_api.VkApi(token=TOKEN)
vk = vk_session.get_api()
longpoll = VkLongPoll(vk_session)

def sender(id, text):
    vk.messages.send(user_id=id, message=text, random_id=0)

class BullsAndCowsGame:
    def __init__(self):
        digits = list('0123456789')
        random.shuffle(digits)
        self.secret = ''.join(digits[:4])
        self.active = True

    def guess(self, number):
        if not self.active:
            return "Игра уже закончена. Начните новую командой /start."

        if len(number) != 4 or not number.isdigit():
            return "Нужно ввести ровно 4 цифры."
        if len(set(number)) != 4:
            return "Цифры не должны повторяться."

        bulls = sum(a == b for a, b in zip(number, self.secret))
        cows = sum(ch in self.secret for ch in number) - bulls

        if bulls == 4:
            self.active = False
            return f"Поздравляю! Вы угадали число {self.secret}!"
        else:
            return f"Быки: {bulls}, Коровы: {cows}"

games = {}

def handle_new_message(user_id, text):
    text = text.strip().lower()
    if text == '/start':
        games[user_id] = BullsAndCowsGame()
        return "Игра началась! Загадано 4 неповторяющиеся цифры (ноль может быть первым). Введите ваше предположение (4 цифры без повторов)."
    if user_id not in games:
        return (
            "🎮 Игра «Быки и коровы»\n\n"
            "Правила:\n"
            "Я загадываю 4 неповторяющиеся цифры (ноль может быть первым).\n"
            "Вы должны угадать число.\n"
            "Каждый ход введите 4 цифры без повторов.\n\n"
            "Быки - цифра стоит на своём месте.\n"
            "Коровы - цифра есть, но не на своём месте.\n\n"
            "Напишите /start, чтобы начать игру."
        )
    return games[user_id].guess(text)


for event in longpoll.listen():
    if event.type == VkEventType.MESSAGE_NEW and event.to_me:
        user_id = event.user_id
        message_text = event.text
        response = handle_new_message(user_id, message_text)
        sender(user_id, response)
