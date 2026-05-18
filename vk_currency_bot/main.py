import vk_api
from vk_api.longpoll import VkLongPoll, VkEventType
from config import TOKEN
from extensions import CurrencyConverter, APIException

# Список доступных валют в читаемом виде
AVAILABLE_CURRENCIES = [
    "евро (EUR)", "доллар (USD)", "рубль (RUB)", "фунт (GBP)",
    "йена (JPY)", "юань (CNY)", "канадский доллар (CAD)", "австралийский доллар (AUD)"
]

def send_message(vk_session, user_id, text):
    """Отправка сообщения пользователю через VK API."""
    vk_session.method('messages.send', {
        'user_id': user_id,
        'message': text,
        'random_id': 0
    })

def handle_help():
    return (
        "Я бот-конвертер валют.\n"
        "Чтобы узнать цену валюты, отправьте сообщение в формате:\n"
        "<имя валюты> <имя валюты> <количество>\n"
        "Например: евро доллар 100\n\n"
        "Доступные команды:\n"
        "/start или /help — эта справка\n"
        "/values — список доступных валют"
    )

def handle_values():
    return "Доступные валюты:\n" + "\n".join(AVAILABLE_CURRENCIES)

def main():
    vk_session = vk_api.VkApi(token=TOKEN)
    longpoll = VkLongPoll(vk_session)

    print("Бот запущен...")
    for event in longpoll.listen():
        if event.type == VkEventType.MESSAGE_NEW and event.to_me:
            msg = event.text.strip()
            user_id = event.user_id

            if msg.lower() in ('/start', '/help'):
                send_message(vk_session, user_id, handle_help())
            elif msg.lower() == '/values':
                send_message(vk_session, user_id, handle_values())
            else:
                parts = msg.split()
                if len(parts) != 3:
                    send_message(vk_session, user_id,
                        "Неверный формат. Ожидается: <валюта> <валюта> <количество>\n"
                        "Пример: евро доллар 100")
                    continue

                base, quote, amount_str = parts
                try:
                    amount = float(amount_str.replace(',', '.'))
                except ValueError:
                    send_message(vk_session, user_id,
                        f"Не удалось распознать число: '{amount_str}'. Количество должно быть числом.")
                    continue

                try:
                    result = CurrencyConverter.get_price(base, quote, amount)
                    # Выводим результат с четырьмя знаками после запятой
                    response_text = f"Цена {amount} {base} в {quote}: {result:.4f}"
                    send_message(vk_session, user_id, response_text)
                except APIException as e:
                    send_message(vk_session, user_id, f"Ошибка: {e}")
                except Exception as e:
                    send_message(vk_session, user_id, f"Неизвестная ошибка: {e}")

if __name__ == '__main__':
    main()