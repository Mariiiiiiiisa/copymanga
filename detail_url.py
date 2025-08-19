import re
import asyncio
import random
from urllib.parse import unquote

import aiohttp
import logging
import execjs
from bs4 import BeautifulSoup
from motor import motor_asyncio

# https://www.mangacopy.com/comic/xinlingduanpian 测试例


with open('..\\headers', 'r', encoding='utf-8') as file:
    headers_lst = eval(file.read())  # 加载请求头池

with open('.\\get_detail.js', 'r', encoding='utf-8') as jsFc:
    getDetailFc = jsFc.read()  # 加载get_detail函数


base_url = 'https://www.mangacopy.com/'

logging.basicConfig(level=logging.INFO,
                    format="%(asctime)s - %(levelname)s: %(message)s")  # 初始化日志

session = None

semaphore = asyncio.Semaphore(5)  # 设置并发

headers = {
    'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
    'accept-language': 'zh-CN,zh;q=0.9',
    'cache-control': 'no-cache',
    # 'cookie': 'webp=1; name=Mariiiiiisa; user_id=e53381c3-d951-11ee-8b35-0678401a7187; avatar="user/cover/copymanga.png"; create="2024-03-03 11:33:45.623517+00:00"; comic_vip=1; cartoon_vip=1; email=""; token=ff46f7160fe72db90c569149eefd5c497861a640; csrftoken=3HBbUMEk2ITZ5KSv3eumusSIbvtvFgtI; sessionid=a317a2uvwmxadnhkih4o8ugtu6vc6kid',
    'pragma': 'no-cache',
    'priority': 'u=0, i',
    'referer': 'https://www.mangacopy.com/web/person/shujia',
    'sec-ch-ua': '"Google Chrome";v="131", "Chromium";v="131", "Not_A Brand";v="24"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-platform': '"Windows"',
    'sec-fetch-dest': 'document',
    'sec-fetch-mode': 'navigate',
    'sec-fetch-site': 'same-origin',
    'sec-fetch-user': '?1',
    'upgrade-insecure-requests': '1',
    'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
}

manga_url = input("please input manga's url")
chapters_url = re.sub('comic', 'comicdetail', manga_url) + '/chapters'  # 获取chapters的url

collection = None


async def get_result(url):
    # 获取results的值
    async with semaphore:
        try:
            logging.info('开始获取results, %s', url)
            async with session.get(url) as response:
                if response.status == 200:
                    chapters_text = await response.text()
                    if chapters_text:
                        results = eval(chapters_text).get('results')
                        return results
                else:
                    logging.info('出现问题，响应状态为%s', response.status, exc_info=True)
        except Exception:
            logging.info('爬取过程出现异常，url为%s', url)


async def scrape_page(url):
    # 爬取page
    async with semaphore:
        try:
            logging.info('开始爬取Url %s', url)
            async with session.get(url) as response:
                if response.status == 200:
                    html = await response.text()
                    if html:
                        return html
                else:
                    logging.info('出现问题，响应状态为%s', response.status, exc_info=True)
        except Exception:
            logging.info('爬取过程出现异常，url为%s', url)


def parse_page(html):
    # 获取漫画信息
    try:
        logging.info('开始解析漫画')
        soup = BeautifulSoup(html, 'lxml')
        item = soup.select_one('.row .col-9.comicParticulars-title-right')

        global title
        title = item.select_one('li h6').text
        messages = {'title': title}

        anther_messages = item.select('ul li span.comicParticulars-right-txt')
        messages['author'] = anther_messages[0].text.strip()
        messages['last_update'] = anther_messages[1].text.strip()
        messages['status'] = anther_messages[2].text.strip()

        return messages

    except Exception:
        logging.info('解析出现异常', exc_info=True)


def message_unquote(lst):
    # 解码url组件，还原中文
    try:
        logging.info('开始解码')

        detail_lsts = []
        for dic in lst:
            name = unquote(dic['name'])
            dic['name'] = name
            detail_lsts.append(dic)
        return detail_lsts
    except Exception:
        logging.info('解码出现问题', exc_info=True)


async def save_message(message):
    # 保存漫画信息，一个一个保存
    try:
        logging.info('开始保存message%s', message)
        await collection.update_one({'title': message['title']}, {'$set': message}, upsert=True)
    except Exception:
        logging.info('保存出现异常', exc_info=True)


async def main():
    random_header = random.choice(headers_lst)
    headers["user-agent"] = random_header["user-agent"]  # 随机跟换请求头

    global session
    session = aiohttp.ClientSession()  # session维持

    result = await get_result(chapters_url)

    get_detail = execjs.compile(getDetailFc)  # 加载到上下文环境中
    detail_lsts = get_detail.call('get_detail', result)

    detail_lst = message_unquote(detail_lsts)

    page_html = await scrape_page(manga_url)
    manga_message = parse_page(page_html)  # 返回一个字典，这个字典包含作者，最后更新时间，连载状态，漫画标题

    client = motor_asyncio.AsyncIOMotorClient('mongodb://localhost:27017')
    db = client['copymanga']
    global collection
    collection = db['copymanga']

    messages = []
    for detail_dic in detail_lst:
        message = {}

        message['name'] = detail_dic['name']
        message['id'] = detail_dic['id']

        messages.append(message)
    manga_message['detail'] = messages
    manga_message['url'] = manga_url

    await save_message(manga_message)

    await session.close()


if __name__ == '__main__':
    loop = asyncio.get_event_loop()
    loop.run_until_complete(main())
