import os
import time
import json
import random
import requests
from datetime import datetime
import pytz

# === CONFIGURATION ===
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN", "")
CHAT_ID = os.environ.get("CHAT_ID", "")
GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")
PEXELS_KEY = os.environ.get("PEXELS_KEY", "")

WARSAW_TZ = pytz.timezone("Europe/Warsaw")
QUIET_START = 23
QUIET_END = 7
POSTS_PER_DAY = 5
# Post every ~3.2 hours during active time (16 hours / 5 posts)
INTERVAL = int((16 * 3600) / POSTS_PER_DAY)

state_file = "recipe_state.json"

# === RECIPE LIST ===
RECIPES = [
    # Итальянская
    {"name": "Паста Карбонара", "cuisine": "🇮🇹 Итальянская", "query": "pasta carbonara"},
    {"name": "Ризотто с грибами", "cuisine": "🇮🇹 Итальянская", "query": "mushroom risotto"},
    {"name": "Тирамису", "cuisine": "🇮🇹 Итальянская", "query": "tiramisu dessert"},
    {"name": "Пицца Маргарита", "cuisine": "🇮🇹 Итальянская", "query": "pizza margherita"},
    {"name": "Лазанья болоньезе", "cuisine": "🇮🇹 Итальянская", "query": "lasagna bolognese"},
    {"name": "Паста Путтанеска", "cuisine": "🇮🇹 Итальянская", "query": "pasta puttanesca"},
    {"name": "Панна котта", "cuisine": "🇮🇹 Итальянская", "query": "panna cotta"},
    # Японская
    {"name": "Рамен с яйцом", "cuisine": "🇯🇵 Японская", "query": "ramen noodle soup"},
    {"name": "Суши с лососем", "cuisine": "🇯🇵 Японская", "query": "salmon sushi"},
    {"name": "Темпура из креветок", "cuisine": "🇯🇵 Японская", "query": "shrimp tempura"},
    {"name": "Онигири", "cuisine": "🇯🇵 Японская", "query": "onigiri rice ball"},
    {"name": "Мисо суп", "cuisine": "🇯🇵 Японская", "query": "miso soup"},
    {"name": "Якитори", "cuisine": "🇯🇵 Японская", "query": "yakitori chicken skewers"},
    # Мексиканская
    {"name": "Тако с говядиной", "cuisine": "🇲🇽 Мексиканская", "query": "beef tacos"},
    {"name": "Гуакамоле", "cuisine": "🇲🇽 Мексиканская", "query": "guacamole"},
    {"name": "Буррито с курицей", "cuisine": "🇲🇽 Мексиканская", "query": "chicken burrito"},
    {"name": "Начос с сыром", "cuisine": "🇲🇽 Мексиканская", "query": "nachos cheese"},
    {"name": "Энчиладас", "cuisine": "🇲🇽 Мексиканская", "query": "enchiladas"},
    # Индийская
    {"name": "Курица Тикка Масала", "cuisine": "🇮🇳 Индийская", "query": "chicken tikka masala"},
    {"name": "Палак Панир", "cuisine": "🇮🇳 Индийская", "query": "palak paneer"},
    {"name": "Самса", "cuisine": "🇮🇳 Индийская", "query": "samosa"},
    {"name": "Бирьяни с бараниной", "cuisine": "🇮🇳 Индийская", "query": "lamb biryani"},
    {"name": "Дал", "cuisine": "🇮🇳 Индийская", "query": "dal lentil soup"},
    {"name": "Наан с чесноком", "cuisine": "🇮🇳 Индийская", "query": "garlic naan bread"},
    # Французская
    {"name": "Луковый суп", "cuisine": "🇫🇷 Французская", "query": "french onion soup"},
    {"name": "Крем-брюле", "cuisine": "🇫🇷 Французская", "query": "creme brulee"},
    {"name": "Говядина по-бургундски", "cuisine": "🇫🇷 Французская", "query": "beef bourguignon"},
    {"name": "Круассан", "cuisine": "🇫🇷 Французская", "query": "croissant pastry"},
    {"name": "Рататуй", "cuisine": "🇫🇷 Французская", "query": "ratatouille"},
    # Украинская и Восточноевропейская
    {"name": "Борщ классический", "cuisine": "🇺🇦 Украинская", "query": "borscht soup"},
    {"name": "Борщ зелёный со щавелем", "cuisine": "🇺🇦 Украинская", "query": "green borscht sorrel"},
    {"name": "Вареники с картошкой", "cuisine": "🇺🇦 Украинская", "query": "varenyky dumplings"},
    {"name": "Вареники с вишней", "cuisine": "🇺🇦 Украинская", "query": "cherry dumplings"},
    {"name": "Котлеты по-киевски", "cuisine": "🇺🇦 Украинская", "query": "chicken kiev"},
    {"name": "Сырники", "cuisine": "🇺🇦 Украинская", "query": "cottage cheese pancakes"},
    # Тайская
    {"name": "Пад Тай", "cuisine": "🇹🇭 Тайская", "query": "pad thai noodles"},
    {"name": "Суп Том Ям", "cuisine": "🇹🇭 Тайская", "query": "tom yum soup"},
    {"name": "Зелёное карри", "cuisine": "🇹🇭 Тайская", "query": "green curry thai"},
    {"name": "Манго с липким рисом", "cuisine": "🇹🇭 Тайская", "query": "mango sticky rice"},
    # Греческая
    {"name": "Мусака", "cuisine": "🇬🇷 Греческая", "query": "moussaka"},
    {"name": "Греческий салат", "cuisine": "🇬🇷 Греческая", "query": "greek salad"},
    {"name": "Спанакопита", "cuisine": "🇬🇷 Греческая", "query": "spanakopita spinach pie"},
    {"name": "Сувлаки", "cuisine": "🇬🇷 Греческая", "query": "souvlaki grilled meat"},
    # Китайская
    {"name": "Пекинская утка", "cuisine": "🇨🇳 Китайская", "query": "peking duck"},
    {"name": "Дим Сам", "cuisine": "🇨🇳 Китайская", "query": "dim sum dumplings"},
    {"name": "Кунг Пао с курицей", "cuisine": "🇨🇳 Китайская", "query": "kung pao chicken"},
    {"name": "Пельмени Гёдза", "cuisine": "🇨🇳 Китайская", "query": "gyoza dumplings"},
    # Испанская
    {"name": "Паэлья с морепродуктами", "cuisine": "🇪🇸 Испанская", "query": "seafood paella"},
    {"name": "Гаспачо", "cuisine": "🇪🇸 Испанская", "query": "gazpacho soup"},
    {"name": "Патас Бравас", "cuisine": "🇪🇸 Испанская", "query": "patatas bravas"},
    {"name": "Тортилья де Пататас", "cuisine": "🇪🇸 Испанская", "query": "spanish tortilla potato"},
    # Турецкая
    {"name": "Шаурма", "cuisine": "🇹🇷 Турецкая", "query": "shawarma wrap"},
    {"name": "Кебаб Адана", "cuisine": "🇹🇷 Турецкая", "query": "adana kebab"},
    {"name": "Баклава", "cuisine": "🇹🇷 Турецкая", "query": "baklava dessert"},
    {"name": "Менемен", "cuisine": "🇹🇷 Турецкая", "query": "menemen eggs tomato"},
    # Американская
    {"name": "Классический чизбургер", "cuisine": "🇺🇸 Американская", "query": "classic cheeseburger"},
    {"name": "Рёбрышки BBQ", "cuisine": "🇺🇸 Американская", "query": "bbq ribs"},
    {"name": "Клэм Чаудер", "cuisine": "🇺🇸 Американская", "query": "clam chowder soup"},
    {"name": "Маффины с черникой", "cuisine": "🇺🇸 Американская", "query": "blueberry muffins"},
    # Марокканская
    {"name": "Таджин с бараниной", "cuisine": "🇲🇦 Марокканская", "query": "lamb tagine"},
    {"name": "Кускус с овощами", "cuisine": "🇲🇦 Марокканская", "query": "couscous vegetables"},
    {"name": "Харира", "cuisine": "🇲🇦 Марокканская", "query": "harira soup"},
    # Перуанская
    {"name": "Севиче с рыбой", "cuisine": "🇵🇪 Перуанская", "query": "fish ceviche"},
    {"name": "Ломо Сальтадо", "cuisine": "🇵🇪 Перуанская", "query": "lomo saltado beef"},
    # Корейская
    {"name": "Пибимпап", "cuisine": "🇰🇷 Корейская", "query": "bibimbap korean rice"},
    {"name": "Токпокки", "cuisine": "🇰🇷 Корейская", "query": "tteokbokki rice cakes"},
    {"name": "Кимчи", "cuisine": "🇰🇷 Корейская", "query": "kimchi fermented"},
    {"name": "Самгёпсаль", "cuisine": "🇰🇷 Корейская", "query": "samgyeopsal grilled pork"},
]

def load_state():
    try:
        with open(state_file, "r") as f:
            return json.load(f)
    except:
        return {"used": [], "last_cuisine": "", "posts_today": 0, "last_date": ""}

def save_state(state):
    with open(state_file, "w") as f:
        json.dump(state, f)

def get_next_recipe(state):
    used = set(state.get("used", []))
    last_cuisine = state.get("last_cuisine", "")

    # Reset if all used
    if len(used) >= len(RECIPES):
        used = set()
        state["used"] = []

    # Filter: not used, not same cuisine as last
    available = [r for r in RECIPES if r["name"] not in used and r["cuisine"] != last_cuisine]

    # If nothing available with different cuisine, just avoid used
    if not available:
        available = [r for r in RECIPES if r["name"] not in used]

    if not available:
        available = RECIPES

    return random.choice(available)

def groq_call(messages):
    try:
        response = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {GROQ_API_KEY}"
            },
            json={
                "model": "llama-3.3-70b-versatile",
                "max_tokens": 900,
                "messages": messages
            },
            timeout=30
        )
        data = response.json()
        return data["choices"][0]["message"]["content"]
    except Exception as e:
        print(f"Groq error: {e}")
        return None

def generate_recipe(recipe):
    prompt = f"""Напиши красивый рецепт для Telegram-канала "Рецепты со всего мира".

Блюдо: {recipe['name']}
Кухня: {recipe['cuisine']}

Используй СТРОГО этот формат (без звёздочек markdown):

🍽 {recipe['name']}
{recipe['cuisine']} кухня

━━━━━━━━━━━━━━━

📝 ИСТОРИЯ БЛЮДА
[1-2 предложения об истории или интересном факте]

━━━━━━━━━━━━━━━

🛒 ИНГРЕДИЕНТЫ
[список ингредиентов с количеством, каждый с новой строки через •]

━━━━━━━━━━━━━━━

👨‍🍳 ПРИГОТОВЛЕНИЕ
[пронумерованные шаги, каждый с новой строки]

━━━━━━━━━━━━━━━

⏱ Время: [время]  |  👥 Порций: [количество]
💡 Совет: [один практический совет]

#рецепты #{recipe['cuisine'].split()[-1].lower()} #кулинария #вкусно"""

    return groq_call([
        {"role": "system", "content": "Ты кулинарный эксперт. Пишешь красивые рецепты для Telegram на русском языке. Строго следуй формату."},
        {"role": "user", "content": prompt}
    ])

def get_photo(query):
    if not PEXELS_KEY:
        return None
    try:
        response = requests.get(
            "https://api.pexels.com/v1/search",
            headers={"Authorization": PEXELS_KEY},
            params={"query": query, "per_page": 10, "orientation": "landscape"},
            timeout=10
        )
        data = response.json()
        photos = data.get("photos", [])
        if photos:
            photo = random.choice(photos[:5])
            return photo["src"]["large"]
        return None
    except Exception as e:
        print(f"Pexels error: {e}")
        return None

def publish(text, photo_url=None):
    try:
        # Send photo first, then text separately
        if photo_url:
            r = requests.post(
                f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendPhoto",
                json={"chat_id": CHAT_ID, "photo": photo_url},
                timeout=15
            )
            if not r.json().get("ok"):
                print(f"Photo failed: {r.json()}")

        # Send text
        response = requests.post(
            f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage",
            json={"chat_id": CHAT_ID, "text": text},
            timeout=15
        )
        result = response.json()
        if result.get("ok"):
            print(f"✅ Published: {text[:50]}...")
            return True
        else:
            print(f"❌ Telegram error: {result}")
            return False
    except Exception as e:
        print(f"Publish error: {e}")
        return False

def is_quiet():
    now = datetime.now(WARSAW_TZ)
    h = now.hour
    return h >= QUIET_START or h < QUIET_END

def get_today():
    return datetime.now(WARSAW_TZ).strftime("%Y-%m-%d")

def run():
    print("🍽 RecipeBot started")
    print(f"📅 {POSTS_PER_DAY} posts/day | Active: {QUIET_END}:00-{QUIET_START}:00 Warsaw")

    state = load_state()

    while True:
        now = datetime.now(WARSAW_TZ)
        today = get_today()

        # Reset daily counter
        if state.get("last_date") != today:
            state["posts_today"] = 0
            state["last_date"] = today
            save_state(state)

        # Check quiet hours
        if is_quiet():
            print(f"🌙 Quiet hours ({now.hour}:00), sleeping...")
            time.sleep(1800)
            continue

        # Check daily limit
        if state["posts_today"] >= POSTS_PER_DAY:
            print(f"✅ Daily limit reached ({POSTS_PER_DAY} posts). Sleeping until tomorrow...")
            time.sleep(3600)
            continue

        # Get recipe
        recipe = get_next_recipe(state)
        print(f"🍳 Generating: {recipe['name']} ({recipe['cuisine']})")

        # Generate text
        text = generate_recipe(recipe)
        if not text:
            print("❌ Failed to generate recipe, retrying in 10 min...")
            time.sleep(600)
            continue

        # Get photo
        photo = get_photo(recipe["query"])
        print(f"📸 Photo: {'found' if photo else 'not found'}")

        # Publish
        success = publish(text, photo)
        if success:
            state["used"].append(recipe["name"])
            state["last_cuisine"] = recipe["cuisine"]
            state["posts_today"] += 1
            save_state(state)
            print(f"📊 Posts today: {state['posts_today']}/{POSTS_PER_DAY}")

        # Wait until next post
        print(f"💤 Next post in {INTERVAL//3600}h {(INTERVAL%3600)//60}min...")
        time.sleep(INTERVAL)

if __name__ == "__main__":
    run()
