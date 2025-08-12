import subprocess
import asyncio

from parse_module.parsing_features.tools import Tools


class ParseVideo:
    def __init__(self):
        pass

    async def parse_video(self, articles: dict):
        tasks = [self._parse_video(articles[key]) for key in articles]
        await asyncio.gather(*tasks)

    async def _parse_video(self, article: dict):
        nm_id = int(article["nm_id"])
        basket, vol_value = Tools.build_basket_for_video(nm_id)
        m3u8_url = f"https://videonme-basket-{basket}.wbbasket.ru/vol{vol_value}/part{nm_id // 10000}/{nm_id}/hls/1440p/index.m3u8"
        try:
            process = await asyncio.create_subprocess_exec(
                "ffmpeg",
                "-i", m3u8_url,
                "-c", "copy",
                "-crf", "30",
                "-t", "20",
                "-bsf:a", "aac_adtstoasc",
                f".data/video_{nm_id}.mp4",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            await process.communicate()
            if process.returncode == 0:
                article["link_to_video"] = m3u8_url
            else:
                article["link_to_video"] = ""
        except Exception as e:
            print(f"❌ Error downloading video for {nm_id}: {e}")
            article["link_to_video"] = ""