import os
import asyncio

import aiohttp
import logging
import execjs
import pymongo
from bs4 import BeautifulSoup
from urllib.parse import urljoin

# https://www.mangacopy.com/comic/xinlingduanpian 测试例

download_url = input('请输入要下载的漫画URL')

logging.basicConfig(level=logging.INFO,
                    format='%(asctime)s - %(levelname)s: %(message)s')  # initiate log

with open('..\headers', 'r', encoding='utf-8') as file:
    headers_lst = eval(file.read())  # load the pool of headers

with open('.\get_url.js', 'r', encoding='utf-8') as code:
    getUrl = code.read()  # load the 'get_url' function

get_url = execjs.compile(getUrl)

client = pymongo.MongoClient('mongodb://localhost:27017/')
db = client['copymanga']
collection = db['copymanga']  # not only one source

messages = collection.find({'url': download_url})  # select the download item
message_lst = messages[0].get('detail')  # which is a list constituted by dict name and id
base_url = messages[0].get('url')
construction_url = '{}/chapter/'.format(base_url)
title = messages[0].get('title')

session = None

semaphore = asyncio.Semaphore(5)


async def scrape_detail(url):
    # scrape per episode of manga
    async with semaphore:
        try:
            logging.info('开始爬取url %s', url)
            async with session.get(url) as response:
                if response.status == 200:
                    detail_html = await response.text()
                    if detail_html:
                        return detail_html
                else:
                    logging.info('爬取URL %s 过程中响应码出现异常 %s', url, response.status, exc_info=True)
        except Exception:
            logging.info('爬取URL %s 过程中出现错误', url, exc_info=True)


def parse_detail(html):
    # parse the html of detail page, to get the contentKey
    soup = BeautifulSoup(html, 'lxml')
    contentKey = soup.select_one('.imageData')['contentkey']

    return contentKey


async def scrape_page(url):
    # scrape per episode of manga
    async with semaphore:
        try:
            logging.info('开始爬取url %s', url)
            async with session.get(url) as response:
                if response.status == 200:
                    page_img = await response.read()
                    if page_img:
                        return page_img
                else:
                    logging.info('爬取URL %s 过程中响应码出现异常 %s', url, response.status, exc_info=True)
        except Exception:
            logging.info('爬取URL %s 过程中出现错误', url, exc_info=True)


def save_image(results, path):
    for page in range(1, len(results)+1):
        image = results[page-1]
        if image:
            try:
                with open('{}\\{}.webp'.format(path, page), 'wb') as file:
                    file.write(image)
            except Exception:
                logging.info('保存出现异常', exc_info=True)
        else:
            logging.info('图像为空')


async def main():
    global session
    session = aiohttp.ClientSession()  # consist session

    try:
        os.mkdir("D:\\Copymanga\\{}".format(title))  # create the manga directory
    except Exception:
        logging.info('出现问题', exc_info=True)

    for message in message_lst:  # the message conclude key have name and id
        id = message['id']
        episode = message['name']
        detail_url = urljoin(construction_url, id)

        detail_html = await scrape_detail(detail_url)
        contentkey = parse_detail(detail_html)

        url_lst = eval(get_url.call('get_url', contentkey))  # invoke the js function

        try:
            os.mkdir("D:\\Copymanga\\{}\\{}".format(title, episode))  # create the manga directory
        except Exception:
            logging.info('出现问题', exc_info=True)

        scrape_page_tasks = [asyncio.create_task(scrape_page(url['url'])) for url in url_lst]
        results = await asyncio.gather(*scrape_page_tasks)  # This is a List

        save_image(results, "D:\\Copymanga\\{}\\{}".format(title, episode))

    await session.close()


if __name__ == '__main__':
    loop = asyncio.get_event_loop()
    loop.run_until_complete(main())
