import requests
from bs4 import BeautifulSoup
from feedgen.feed import FeedGenerator
from datetime import datetime
import json
import os

# --- НАСТРОЙКИ ---
BLOG_URL = 'https://lotele.ru/blog'
BASE_URL = 'https://lotele.ru'
OUTPUT_FILE = 'rss/lotele.xml'
CACHE_FILE = 'rss/cache_lotele.json'
BLOG_TITLE = 'Lotele Blog'
BLOG_LINK = BLOG_URL
BLOG_DESC = 'Последние статьи из блога Lotele'
# --------------------

def load_cache():
    if os.path.exists(CACHE_FILE):
        with open(CACHE_FILE, 'r', encoding='utf-8') as f:
            return set(json.load(f))
    return set()

def save_cache(cache):
    with open(CACHE_FILE, 'w', encoding='utf-8') as f:
        json.dump(list(cache), f, ensure_ascii=False)

def fetch_articles():
    resp = requests.get(BLOG_URL)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.content, 'html.parser')
    items = []
    for post in soup.select('article'):
        a = post.find('a', href=True)
        img = post.find('img', src=True)
        date_tag = post.find('time')
        if not a: continue
        title = a.get_text(strip=True)
        link = BASE_URL + a['href']
        img_src = img['src'] if img else None
        pub_date = date_tag['datetime'] if date_tag and 'datetime' in date_tag.attrs else datetime.utcnow().isoformat()
        items.append({
            'id': link,
            'title': title,
            'link': link,
            'img': img_src,
            'pub_date': pub_date
        })
    return items

def generate_rss(entries):
    fg = FeedGenerator()
    fg.title(BLOG_TITLE)
    fg.link(href=BLOG_LINK, rel='alternate')
    fg.description(BLOG_DESC)
    fg.language('ru')

    for e in entries:
        fe = fg.add_entry()
        fe.id(e['id'])
        fe.title(e['title'])
        fe.link(href=e['link'])
        fe.pubDate(e['pub_date'])
        if e['img']:
            fe.enclosure(e['img'], 0, 'image/jpeg')

    fg.rss_file(OUTPUT_FILE)

def main():
    cache = load_cache()
    articles = fetch_articles()
    new = [a for a in articles if a['id'] not in cache]
    if new:
        generate_rss(articles)
        cache.update(a['id'] for a in new)
        save_cache(cache)
        print(f'Добавлено {len(new)} новых статей.')
    else:
        print('Новых статей нет.')

if __name__ == '__main__':
    main()
