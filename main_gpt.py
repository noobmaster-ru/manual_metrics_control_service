import os
import json
import requests
from datetime import date, timedelta
from deepdiff import DeepDiff

BASE_DIR = "snapshots"

def save_snapshot(product_data):
    today_str = str(date.today())
    nm_id = product_data["nm_id"]

    # Папка для сегодняшнего дня
    day_dir = os.path.join(BASE_DIR, today_str)
    os.makedirs(day_dir, exist_ok=True)

    # Сохраняем JSON
    json_path = os.path.join(day_dir, f"{nm_id}.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(product_data, f, ensure_ascii=False, indent=4)

    # Сохраняем фото
    photos_dir = os.path.join(day_dir, str(nm_id))
    os.makedirs(photos_dir, exist_ok=True)

    photo_links = product_data["link_to_photos"].split(";")
    for idx, url in enumerate(photo_links, start=1):
        if url.strip():
            img_path = os.path.join(photos_dir, f"{idx}.webp")
            download_file(url.strip(), img_path)

def download_file(url, path):
    r = requests.get(url, timeout=10)
    if r.status_code == 200:
        with open(path, "wb") as f:
            f.write(r.content)

def compare_with_previous_day(product_data):
    nm_id = product_data["nm_id"]
    yesterday_str = str(date.today() - timedelta(days=1))
    yesterday_path = os.path.join(BASE_DIR, yesterday_str, f"{nm_id}.json")

    if not os.path.exists(yesterday_path):
        print("Вчерашний слепок не найден — сравнение невозможно.")
        return

    with open(yesterday_path, "r", encoding="utf-8") as f:
        old_data = json.load(f)

    diff = DeepDiff(old_data, product_data, ignore_order=True)
    if diff:
        print(f"Изменения для {nm_id}:")
        print(json.dumps(diff, ensure_ascii=False, indent=4))
    else:
        print(f"Изменений для {nm_id} нет.")

if __name__ == "__main__":
    # Пример данных
    product = {
        "nm_id": 272776174,
        "organic_position": 8,
        "promo_position": 3,
        "price": 103791,
        "nmFeedbacks": 65,
        "nmReviewRating": 5,
        "five_last_feedbacks_rating": 5.0,
        "text_of_last_feedback": "Все понравилось)",
        "rate_of_last_feedback": 5,
        "page": 1,
        "link": "https://www.wildberries.ru/catalog/272776174/detail.aspx",
        "name": "iPhone 16 Pro 256 White Sim+eSim",
        "remains": 5,
        "number_of_images": 7,
        "description": "Смартфон Apple iPhone 16 Pro White Titanium ...",
        "link_to_photos": "https://basket-17.wbbasket.ru/vol2727/part272776/272776174/images/big/1.webp;https://basket-17.wbbasket.ru/vol2727/part272776/272776174/images/big/2.webp",
        "link_to_video": "https://videonme-basket-12.wbbasket.ru/vol142/part27277/272776174/hls/1440p/index.m3u8"
    }

    save_snapshot(product)
    compare_with_previous_day(product)