from lxml import html
import re
import json
import requests
from urllib.parse import urljoin
import mysql.connector
import os
import gzip

base_url="https://books.toscrape.com/"
with open("xpaths.json", "r") as f:
    XPATHS = json.load(f)

headers = {
        'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
        'accept-language': 'en-US,en;q=0.9',
        'cache-control': 'no-cache',
        'pragma': 'no-cache',
        'priority': 'u=0, i',
        'referer': 'https://books.toscrape.com/',
        'sec-ch-ua': '"Not:A-Brand";v="99", "Google Chrome";v="145", "Chromium";v="145"',
        'sec-ch-ua-mobile': '?0',
        'sec-ch-ua-platform': '"Windows"',
        'sec-fetch-dest': 'document',
        'sec-fetch-mode': 'navigate',
        'sec-fetch-site': 'same-origin',
        'sec-fetch-user': '?1',
        'upgrade-insecure-requests': '1',
        'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36',
        # 'cookie': '_gcl_au=1.1.1121010527.1773899531; _gid=GA1.2.362445554.1773899533; _ga=GA1.1.1502612679.1773408617; _fbp=fb.1.1773899532647.25529123894767585; moe_uuid=005a9800-88e6-414a-9244-ee3bf6b15efa; _ga_51NSXH673Q=GS2.1.s1773899532$o1$g0$t1773899534$j58$l0$h0; _ga_CRJBK2R8LM=GS2.1.s1773899532$o1$g0$t1773899534$j58$l0$h0; _ga_KQE6QVSPD1=GS2.1.s1773899540$o2$g1$t1773899821$j34$l0$h0',
    }

def parser():
    url=base_url
    pages_url=[]

    while url:
        pages_url.append({
            "url":url,
            "status":"pending"
        })
        response = requests.get(url, headers=headers)
        tree = html.fromstring(response.content)
        nextPage_path = tree.xpath('string(//li[@class="next"]/a/@href)')
        if nextPage_path:
            url = urljoin(url, nextPage_path)
        else:
            break

    return pages_url

def parser_data(url,id):
    file_name=str(id)
    os.makedirs("html_pages", exist_ok=True)
    file_path = f"html_pages/page-{file_name}.html.gz"

    response = requests.get(url, headers=headers, timeout=15)
    response.raise_for_status()

    if not os.path.exists(file_path):
        with gzip.open(file_path, 'wt', encoding='utf-8') as f:
            f.write(response.text)
        print(f"  Saved backup: {file_path}")
    else:
        print(f"  Backup exists, skipping save: {file_path}")

    tree = html.fromstring(response.text)
    return extract_data(tree,file_name)

def extract_data(tree,file_name):
    products=[]
    prod_path=tree.xpath(XPATHS["prod_path"])
    for prod in prod_path:
        imageUrl_path=prod.xpath(XPATHS["image_path"])
        prodUrl_path=prod.xpath(XPATHS["prodUrl_path"])
        prod_dict={
            "page_no":f"page-{file_name}",
            "name":prod.xpath(XPATHS["name_path"]),
            "prod_url":f"{base_url}{prodUrl_path}",
            "imageUrl":urljoin(base_url, imageUrl_path),
            "price":prod.xpath(XPATHS["price_path"]),
            "availability":prod.xpath(XPATHS["availability_path"]).strip()
        }
        products.append(prod_dict)

    return products
