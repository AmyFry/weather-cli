# 🌤 Weather CLI — Погода в терминале

Консольная утилита для получения текущей погоды и прогноза на 3 дня от OpenWeatherMap.

## Возможности

- 🌍 Текущая погода в любом городе
- 📅 Прогноз на 3 дня
- 💾 Сохранение результата в файл
- 🔍 Подробный режим (`--verbose`)
- 🐳 Готов к запуску в Docker

## Установка и запуск
1.  Клонируйте репозиторий.
2.  Создайте файл `.env` в корне проекта и добавьте в него ваш API-ключ OpenWeatherMap:

### Локально
```bash
pip install -r requirements.txt
python pet_weather.py --city Moscow

### Через Docker
docker build -t weather-cli .
docker run weather-cli --city London

### Примеры
# Текущая погода
python pet_weather.py -c Moscow

# Прогноз на 3 дня
python pet_weather.py -c London --days 3

# Подробный вывод
python pet_weather.py -c Tokyo -v

# Сохранить результат
python pet_weather.py -c Paris -s