# city = input('Введите название города: ')
# print(f'Показываю погоду для города {city}')
# print('Температура: -4')

# test_data = {
#     'красноярск': {'temp': '-34', 'humidity': '35% влажность', 'wind': 'ветер: умеренный'},
#     'братск': {'temp': '-24', 'humidity': '15% влажность', 'wind': 'ветер: сильный'},
#     'минск': {'temp': '-4', 'humidity': '5% влажность', 'wind': 'ветер: слабый'}}

# city = input('Введите название города: ').lower()

# if city in test_data:
#     data = test_data[city]
#     print(f'Погода в городе {city}: {data['temp']}C, {data['humidity']}, {data['wind']}')
# else:
#     print('Город не найден в базе')

import os
from dotenv import load_dotenv
import requests
import argparse
from datetime import datetime

load_dotenv()

parser = argparse.ArgumentParser(description='Погодная утилита')
parser.add_argument('--city', '-c', required=True, help='Название города (на английском)')
parser.add_argument('--verbose', '-v', action='store_true', help='Показывать больше деталей')
parser.add_argument('--save', '-s', action='store_true', help='Сохранить результат в файл')
parser.add_argument('--days', '-d', type=int, default=1, choices=[1, 3], help='Прогноз на N дней (1 или 3)')

args = parser.parse_args()
city = args.city

API_KEY = os.getenv('OPENNWEATHER_API_KEY')

if not API_KEY:
    raise ValueError('Переменная окружения не найдена. Проверьте файл .env')


if args.days == 1:
    url = f'http://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric&lang=ru'
else:
    url = f'http://api.openweathermap.org/data/2.5/forecast?q={city}&appid={API_KEY}&units=metric&lang=ru'

response = None

try:
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    data = response.json()

except requests.exceptions.ConnectionError:
    print("❌ Ошибка: Нет соединения с интернетом")
    print("   Проверьте подключение и попробуйте снова")
    exit(1)

except requests.exceptions.Timeout:
    print("❌ Ошибка: Сервер не отвечает (таймаут)")
    print("   Попробуйте позже")
    exit(1)

except requests.exceptions.HTTPError as e:
    if response.status_code == 401:
        print("❌ Ошибка: Неверный API ключ")
        print("   Проверьте ключ в файле .env")
    elif response.status_code == 404:
        print(f"❌ Ошибка: Город '{city}' не найден")
        print("Проверьте название (используйте английские буквы)")
    else:
        print(f"❌ Ошибка HTTP: {e}")
    exit(1)       

except requests.exceptions.RequestException as e:
    print(f'❌ Неизвестная ошибка при запросе: {e}')
    exit(1)

except Exception as e:
    print(f'❌ Неожиданная ошибка: {e}')
    exit(1)



def format_weather_data(weather_item, day_name='Сейчас'):
    temp = weather_item['main']['temp']
    feels_like = weather_item['main']['feels_like']
    humidity = weather_item['main']['humidity']
    wind = weather_item['wind']['speed']
    description = weather_item['weather'][0]['description']

    weather_emoji = '🌡'
    if 'дождь' in description.lower():
        weather_emoji = '🌧 '
    elif 'облачно' in description.lower():
        weather_emoji = '☁️ '
    elif any(word in description.lower() for word in ['солн', 'ясн']):
        weather_emoji = '☀️ '
    elif 'снег' in description.lower():
        weather_emoji = '❄️ '

    output = f"\n{'='*40}\n"
    output += f'{weather_emoji} {day_name.upper()}\n'
    output += f"{'='*40}\n"
    output += f'🌡 Температура: {temp:.1f}°C (ощущается как {feels_like:.1f}°C)\n'
    output += f"☁️  Описание: {description}\n"
    output += f"💧 Влажность: {humidity}%\n"
    output += f"💨 Ветер: {wind:.1f} м/с\n"

    if args.verbose:
        pressure = weather_item['main']['pressure']
        output += f"⚡ Давление: {pressure} гПа\n"

    return output

def show_forecast(data):
    city_name = data['city']['name']
    print(f"\n{'='*50}")
    print(f"📅 ПРОГНОЗ ПОГОДЫ ДЛЯ ГОРОДА {city_name.upper()} НА 3 ДНЯ")
    print(f"{'='*50}")

    forecast_list = data['list'][::8]
    forecast_list = forecast_list[:3]

    days_names = ['Сегодня', 'Завтра', 'Послезавтра']
    all_output = ''

    for i, forecast in enumerate(forecast_list):
        date = datetime.fromtimestamp(forecast['dt']).strftime('%d.%m')
        day_output = format_weather_data(forecast, f"{days_names[i]} ({date})")
        print(day_output)
        all_output += day_output + "\n"

    return all_output


def show_current_weather(data):
    city_name = data['name']
    output = format_weather_data(data, f'ПОГОДА В ГОРОДЕ: {city_name.upper()}')
    if args.verbose and 'coord' in data:
        output += f"🗺 Координаты: {data['coord']['lon']}, {data['coord']['lat']}\n"
    output += '='*40
    print(output)
    return output


if args.days == 1:
    result_output = show_current_weather(data)
else:
    result_output = show_forecast(data)

if args.save:
    filename = f"weather_{city}_{args.days}day.txt"
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(result_output)
    print(f"\n💾 Результат сохранён в файл: {filename}")



