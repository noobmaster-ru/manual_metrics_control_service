import aiohttp
import asyncio
from itertools import islice
import json
from datetime import date, timedelta
from parse_module.parse_wb_site_class import ParseWbSiteClass
import time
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
    start = time.time()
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

        # парсим фото и видео асинхронно
        await asyncio.gather(
            parser.parse_photo(result_answer_parsing),
            parser.parse_video(result_answer_parsing)
        )

        for key, value in result_answer_parsing.items():
            # Сохраняем JSON
            os.makedirs(f"snapshots/{key}", exist_ok=True)
            with open(f"snapshots/{key}/{key}.json", "w", encoding="utf-8") as f:
                json.dump(value, f, ensure_ascii=False, indent=4)

            photo_preview = value["link_to_photos"].split(";")[0]
            img_path = os.path.join(f"snapshots/{key}", f"photo.webp")
            download_file(photo_preview.strip(), img_path)

            # photo_links = value["link_to_photos"].split(";")
            # for idx, url in enumerate(photo_links, start=1):
            #     if url.strip():
            #         img_path = os.path.join(f"snapshots/{key}", f"{idx}.webp")
            #         download_file(url.strip(), img_path)
            print(f"save nm_id {key}")
        print("done exec_time: ", time.time() - start)

    


if __name__ == "__main__":
    if os.path.exists("snapshots"):
        shutil.rmtree("snapshots")
    os.makedirs("snapshots")
    keyword = input("Keyword: ")
    asyncio.run(main(keyword, 10))