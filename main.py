import aiohttp
import asyncio
from itertools import islice
import json
from datetime import date, timedelta
from parse_module.parse_wb_site_class import ParseWbSiteClass

import os 
import shutil
import requests

def download_file(url, path):
    r = requests.get(url, timeout=10)
    if r.status_code == 200:
        with open(path, "wb") as f:
            f.write(r.content)


async def main(keyword: str, NUMBER_OF_PARSING: int):
    parser = ParseWbSiteClass()
    articles = {}
    tasks = []
    async with aiohttp.ClientSession() as session:
        tasks.append(parser.parse_first_page(session, keyword, articles))
        tasks.append(parser.parse_page_number_(session, keyword, "2", articles))
        tasks.append(parser.parse_page_number_(session, keyword, "3", articles))
        await asyncio.gather(*tasks)

        result = dict(
            sorted(
                articles.items(), key=parser.sort_key
            )  # сортировка по возврастанию organic_position
        )
        result_answer_parsing = dict(islice(result.items(), NUMBER_OF_PARSING))

        # парсим ПЕРВОЕ фото и ОПИСАНИЕ только для первых NUMBER_OF_PARSING артикулов отсортированных
        await parser.parse_photo(result_answer_parsing)

        # парсим ссылку на видео(если есть, если нет , то "")
        await parser.parse_video(result_answer_parsing)


        # Папка для сегодняшнего дня
        today_str = str(date.today())
        BASE_DIR = "snapshots"
        day_dir = os.path.join(BASE_DIR, today_str)
        os.makedirs(day_dir, exist_ok=True)

        for key, value in result_answer_parsing.items():
            # Сохраняем JSON
            nm_id_dir = os.path.join(day_dir, f"{key}")
            os.makedirs(nm_id_dir, exist_ok=True)
            json_path = os.path.join(nm_id_dir, f"{key}.json")
            with open(json_path, "w", encoding="utf-8") as f:
                json.dump(value, f, ensure_ascii=False, indent=4)
        
            # Сохраняем фото
            photos_dir = os.path.join(day_dir, str(key))
            os.makedirs(photos_dir, exist_ok=True)

            photo_links = value["link_to_photos"].split(";")
            for idx, url in enumerate(photo_links, start=1):
                if url.strip():
                    img_path = os.path.join(photos_dir, f"{idx}.webp")
                    download_file(url.strip(), img_path)
            print(f"save nm_id {key}")

        return result_answer_parsing
    


if __name__ == "__main__":
    if os.path.exists("snapshots"):
        shutil.rmtree("snapshots")
    os.makedirs("snapshots")
    keyword = input("Keyword: ")
    asyncio.run(main(keyword, 10))