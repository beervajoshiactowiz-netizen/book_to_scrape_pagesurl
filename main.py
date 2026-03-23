from parser import parser,parser_data
from model import Urls,Books
from db_config import create_table, insert_into_db,fetch_url,update_status
import time
import threading
from pydantic import ValidationError


url_table_name = "pagesUrl"
books_table_name="bookdata"
MAX_WORKERS = 25

def main():
    create_table(url_table_name,books_table_name)
    url_data = parser()
    validated_url = []
    for url in url_data:
        try:
            validated_url.append(Urls(**url))
        except Exception as e:
            print("Validation Error: ", e)
    if validated_url:
        insert_into_db(url_table_name, validated_url)

    urls = list(fetch_url(url_table_name))
    print(f"Total cities to process: {len(urls)}\n")

    total_inserted = 0
    total_skipped = 0
    results = {}
    lock = threading.Lock()

    def fetch(url, id):
        data = parser_data(url, id)
        with lock:
            results[url] = data

    for i in range(0, len(urls), MAX_WORKERS):
        batch = urls[i:i + MAX_WORKERS]
        threads = [threading.Thread(target=fetch, args=(url,id)) for url,id in batch]

        for t in threads: t.start()
        for t in threads: t.join()

        # insert after each batch
        all_outlets = []
        for url,id in batch:
            for outlet in results.get(url, []):
                try:
                    all_outlets.append(Books(**outlet))
                except ValidationError as e:
                    total_skipped += 1
                    print(f"  Skipped: {e}")

        if all_outlets:
            insert_into_db(books_table_name, all_outlets)
            total_inserted += len(all_outlets)
            for url, id in batch:
                if results.get(url):  # only mark done if data was fetched
                    update_status(url_table_name,"done", url)
                    print(f"  Marked done: {url}")
    print(f"\nTotal inserted: {total_inserted}, skipped: {total_skipped}")

if __name__ == "__main__":
    st = time.time()
    main()
    et = time.time()
    print(f"Done in {et - st:.2f}s")
