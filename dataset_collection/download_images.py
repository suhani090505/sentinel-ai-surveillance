from icrawler.builtin import GoogleImageCrawler
import os

queries = [
    "cctv person walking",
    "security camera person carrying backpack",
    "man holding rifle security camera",
    "abandoned car roadside",
    "motorcycle parked street",
    "truck road surveillance",
    "suspicious bag floor",
    "fuel canister container"
]

base_dir = "dataset_collection/images_raw"

os.makedirs(base_dir, exist_ok=True)

for query in queries:
    print(f"Downloading images for: {query}")

    crawler = GoogleImageCrawler(
        storage={"root_dir": os.path.join(base_dir, query)},
        downloader_threads=4,
        parser_threads=2
    )

    crawler.crawl(
        keyword=query,
        max_num=200,
        min_size=(200, 200)
    )

print("Download completed.")