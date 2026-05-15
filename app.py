# from fastapi import FastAPI, Request
# from fastapi.responses import HTMLResponse, JSONResponse
# from fastapi.staticfiles import StaticFiles
# from fastapi.templating import Jinja2Templates
# import feedparser
# import requests
# from bs4 import BeautifulSoup
# from datetime import datetime

# app = FastAPI()

# app.mount("/static", StaticFiles(directory="static"), name="static")
# templates = Jinja2Templates(directory="templates")

# RSS_FEEDS = [
#     "https://kataksh.com/rss",
   
# ]

# KEYWORDS = {
#     "Crime": ["murder", "crime", "police"],
#     "Politics": ["minister", "election"],
#     "Disaster": ["fire", "flood"],
# }

# news_cache = []

# def categorize_news(title):
#     title = title.lower()
#     for category, words in KEYWORDS.items():
#         for word in words:
#             if word in title:
#                 return category
#     return "General"

# def fetch_rss_news():
#     global news_cache
#     collected_news = []

#     for feed_url in RSS_FEEDS:
#         feed = feedparser.parse(feed_url)

#         for entry in feed.entries[:10]:
#             collected_news.append({
#                 "title": entry.get("title", ""),
#                 "link": entry.get("link", ""),
#                 "published": entry.get("published", ""),
#                 "category": categorize_news(entry.get("title", "")),
#                 "source": feed_url,
#                 "fetched_at": str(datetime.now())
#             })

#     news_cache = collected_news

# @app.get("/")
# def home(request: Request):
#     fetch_rss_news()
#     return templates.TemplateResponse(
#         "index.html",
#         {"request": request, "news": news_cache}
#     )

# @app.get("/api/news")
# def api_news():
#     fetch_rss_news()
#     return JSONResponse(content=news_cache)

# @app.get("/scrape")
# def scrape():
#     html = requests.get("https://www.esakal.com").text
#     soup = BeautifulSoup(html, "html.parser")

#     headlines = []
#     for h in soup.find_all("h2")[:10]:
#         headlines.append(h.text.strip())

#     return {"headlines": headlines}



from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

import feedparser
import requests
from bs4 import BeautifulSoup

from datetime import datetime
import os

# =====================================================
# FASTAPI APP
# =====================================================

app = FastAPI()

# =====================================================
# BASE DIRECTORY
# =====================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# =====================================================
# STATIC + TEMPLATE
# =====================================================

app.mount(
    "/static",
    StaticFiles(directory=os.path.join(BASE_DIR, "static")),
    name="static"
)

templates = Jinja2Templates(
    directory=os.path.join(BASE_DIR, "templates")
)

# =====================================================
# FREE API KEYS
# =====================================================

NEWS_API_KEY = "YOUR_NEWSAPI_KEY"

# =====================================================
# RSS FEEDS
# =====================================================

RSS_FEEDS = [

   

]

# =====================================================
# KEYWORDS
# =====================================================

KEYWORDS = {

    "Crime": [
        "crime",
        "murder",
        "police",
        "attack"
    ],

    "Politics": [
        "minister",
        "election",
        "government"
    ],

    "Disaster": [
        "fire",
        "flood",
        "earthquake"
    ],

    "Sports": [
        "cricket",
        "ipl",
        "football"
    ]
}

# =====================================================
# GLOBAL CACHE
# =====================================================

news_cache = []

# =====================================================
# CATEGORY DETECTION
# =====================================================

def categorize_news(title):

    title = title.lower()

    for category, words in KEYWORDS.items():

        for word in words:

            if word in title:
                return category

    return "General"

# =====================================================
# FETCH FREE API NEWS
# =====================================================

def fetch_api_news():

    api_news = []

    try:

     
        url = (
            "https://newsdata.io/api/1/news"
            f"?apikey={NEWSDATA_API_KEY}"
            "&country=in"
            "&language=en"
        )
        response = requests.get(
            url,
            timeout=10
        )

        data = response.json()

        articles = data.get("articles", [])

        for item in articles:

            title = item.get("title", "")

            api_news.append({

                "title": title,

                "link": item.get("url", ""),

                "published": item.get(
                    "publishedAt",
                    ""
                ),

                "category": categorize_news(title),

                "source": "NewsAPI",

                "type": "api",

                "fetched_at": str(datetime.now())
            })

    except Exception as e:

        print("FREE API ERROR:", e)

    return api_news

# =====================================================
# FETCH RSS NEWS
# =====================================================

def fetch_rss_news():

    rss_news = []

    for feed_url in RSS_FEEDS:

        try:

            feed = feedparser.parse(feed_url)

            # invalid feed protection
            if not feed.entries:
                continue

            for entry in feed.entries[:10]:

                title = entry.get("title", "")

                rss_news.append({

                    "title": title,

                    "link": entry.get("link", ""),

                    "published": entry.get(
                        "published",
                        ""
                    ),

                    "category": categorize_news(title),

                    "source": feed_url,

                    "type": "rss",

                    "fetched_at": str(datetime.now())
                })

        except Exception as e:

            print("RSS ERROR:", feed_url, e)

            continue

    return rss_news

# =====================================================
# SCRAPER
# =====================================================

def scrape_news():

    scraped_news = []

    try:

        html = requests.get(
            "https://www.esakal.com",
            timeout=10
        ).text

        soup = BeautifulSoup(
            html,
            "html.parser"
        )

        for h in soup.find_all("h2")[:10]:

            title = h.text.strip()

            scraped_news.append({

                "title": title,

                "link": "",

                "published": "",

                "category": categorize_news(title),

                "source": "Web Scraper",

                "type": "scraping",

                "fetched_at": str(datetime.now())
            })

    except Exception as e:

        print("SCRAPER ERROR:", e)

    return scraped_news

# =====================================================
# REMOVE DUPLICATES
# =====================================================

def remove_duplicates(news_list):

    unique_news = []

    seen_titles = set()

    for item in news_list:

        title = item["title"]

        if title not in seen_titles:

            seen_titles.add(title)

            unique_news.append(item)

    return unique_news

# =====================================================
# FETCH ALL NEWS
# =====================================================

def fetch_all_news():

    global news_cache

    all_news = []

    # -----------------------------------------
    # 1. FREE API
    # -----------------------------------------

    try:

        api_news = fetch_api_news()

        all_news.extend(api_news)

        print("FREE API SUCCESS")

    except Exception as e:

        print("FREE API FAILED:", e)

    # -----------------------------------------
    # 2. RSS FEEDS
    # -----------------------------------------

    try:

        rss_news = fetch_rss_news()

        all_news.extend(rss_news)

        print("RSS SUCCESS")

    except Exception as e:

        print("RSS FAILED:", e)

    # -----------------------------------------
    # 3. SCRAPING
    # -----------------------------------------

    try:

        scraped_news = scrape_news()

        all_news.extend(scraped_news)

        print("SCRAPER SUCCESS")

    except Exception as e:

        print("SCRAPER FAILED:", e)

    # -----------------------------------------
    # REMOVE DUPLICATES
    # -----------------------------------------

    news_cache = remove_duplicates(all_news)

# =====================================================
# HOME
# =====================================================

@app.get("/", response_class=HTMLResponse)
def home(request: Request):

    fetch_all_news()

    return templates.TemplateResponse(

        "index.html",

        {
            "request": request,
            "news": news_cache
        }
    )

# =====================================================
# JSON API
# =====================================================

@app.get("/api/news")
def api_news():

    fetch_all_news()

    return JSONResponse(content=news_cache)

# =====================================================
# SCRAPER TEST
# =====================================================

@app.get("/scrape")
def scrape():

    return JSONResponse(
        content=scrape_news()
    )

# =====================================================
# HEALTH CHECK
# =====================================================

@app.get("/health")
def health():

    return {

        "status": "running",

        "rss_feeds": len(RSS_FEEDS),

        "news_count": len(news_cache),

        "server_time": str(datetime.now())
    }

# =====================================================
# MAIN
# =====================================================

if __name__ == "__main__":

    import uvicorn

    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000
    )