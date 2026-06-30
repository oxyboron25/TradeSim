import json
import logging
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.core.cache import cache

logger = logging.getLogger(__name__)


@api_view(["GET"])
def market_news(request):
    cache_key = "market_news"
    cached = cache.get(cache_key)
    if cached:
        return Response(cached)

    try:
        import yfinance as yf
        news_data = yf.Search("markets").news or []
        articles = [
            {
                "title": a.get("title", ""),
                "summary": a.get("summary", ""),
                "publisher": a.get("publisher", ""),
                "link": a.get("link", ""),
                "published": a.get("providerPublishTime"),
            }
            for a in news_data[:20]
        ]
        cache.set(cache_key, articles, 300)
        return Response(articles)
    except Exception as e:
        logger.warning("News fetch failed: %s", e)
        return Response([])
