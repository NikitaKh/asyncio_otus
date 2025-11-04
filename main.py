import asyncio
import aiohttp
import signal

from bs4 import BeautifulSoup

async def parse_news(content):
    clean = BeautifulSoup(content, 'lxml')
    all_items = clean.find_all('span', class_='titleline')
    for item in all_items:
        a_element = item.find('a', href=True)
        print(a_element['href'])

async def parse_comment_links(content, url):
    clean = BeautifulSoup(content, 'lxml')
    all_items = clean.find_all('td', class_='subtext')
    for item in all_items:
        a_elements = item.find_all('a', href=True)
        data = await fetch_data(url + a_elements[3]['href'])
        print(BeautifulSoup(data, 'lxml').find_all('a', href=True))

async def fetch_data(url):
    async with aiohttp.ClientSession() as session:
        async with session.get(url, verify_ssl=False) as response:
            return await response.text()

async def crawler(url: str):
    while True:
        data = await fetch_data(url)
        await parse_news(data) # Парсим страницу с новостями и принтуем ссылки новостей.
        await parse_comment_links(data, url) # Парсим страницу с новостями и принтуем href элементы со страницы с комментариями.
        await asyncio.sleep(60)

async def main():
    url = "https://news.ycombinator.com/"

    stop_event = asyncio.Event()

    loop = asyncio.get_running_loop()

    for sig in (signal.SIGINT, signal.SIGTERM):
        loop.add_signal_handler(sig, stop_event.set)

    crawler_task = asyncio.create_task(crawler(url))
    await crawler_task

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Получен KeyboardInterrupt, завершаем")