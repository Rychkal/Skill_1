import requests

# Пользовательское исключение
class APIException(Exception):
    pass

# Класс для получения курсов валют и расчёта стоимости
class CurrencyConverter:
    # Словарь соответствия русских названий и международных кодов
    CURRENCY_MAP = {
        'евро': 'EUR',
        'доллар': 'USD',
        'рубль': 'RUB',
        'фунт': 'GBP',
        'йена': 'JPY',
        'юань': 'CNY',
        'канадский доллар': 'CAD',
        'австралийский доллар': 'AUD'
    }

    @staticmethod
    def _get_code(name: str) -> str:
        """Преобразует название валюты (русское или код) в трёхбуквенный код."""
        name = name.lower().strip()
        # Если это уже код в верхнем регистре (например, EUR)
        if len(name) == 3 and name.isalpha():
            return name.upper()
        # Ищем в словаре
        code = CurrencyConverter.CURRENCY_MAP.get(name)
        if not code:
            raise APIException(f"Неизвестная валюта: '{name}'. Используйте /values для списка.")
        return code

    @staticmethod
    def get_price(base: str, quote: str, amount: float) -> float:
        """
        Статический метод для перевода валюты.
        Принимает:
            base  - валюта, цену которой надо узнать
            quote - валюта, в которой выражается цена
            amount - количество базовой валюты
        Возвращает итоговую сумму в валюте quote.
        """
        base_code = CurrencyConverter._get_code(base)
        quote_code = CurrencyConverter._get_code(quote)

        if base_code == quote_code:
            raise APIException("Нельзя перевести валюту саму в себя")

        # Используем бесплатный ExchangeRate API (не требует ключа)
        url = f"https://api.exchangerate-api.com/v4/latest/{base_code}"
        try:
            response = requests.get(url)
            response.raise_for_status()  # бросит исключение при статусе не 200
        except requests.RequestException as e:
            raise APIException(f"Ошибка при подключении к сервису курсов: {e}")

        data = response.json()
        rates = data.get('rates', {})
        if quote_code not in rates:
            raise APIException(f"Валюта '{quote}' не поддерживается или не найдена")

        rate = rates[quote_code]
        return amount * rate