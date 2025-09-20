import requests
from typing import Dict, List, Optional
from datetime import datetime
from config import NEWS_API_KEY


class NewsService:
    def __init__(self):
        self.api_key = NEWS_API_KEY
        self.base_url = "https://newsapi.org/v2"
    
    def get_top_headlines(self, country: str = "us", category: Optional[str] = None, 
                         page_size: int = 10) -> Dict:
        url = f"{self.base_url}/top-headlines"
        params = {
            "apiKey": self.api_key,
            "country": country,
            "pageSize": page_size
        }
        
        if category:
            params["category"] = category
        
        response = requests.get(url, params=params)
        response.raise_for_status()
        return response.json()
    
    def search_news(self, query: str, sort_by: str = "publishedAt", 
                   page_size: int = 10, language: str = "en") -> Dict:
        url = f"{self.base_url}/everything"
        params = {
            "apiKey": self.api_key,
            "q": query,
            "sortBy": sort_by,
            "pageSize": page_size,
            "language": language
        }
        
        response = requests.get(url, params=params)
        response.raise_for_status()
        return response.json()
    
    def get_news_by_source(self, sources: str, page_size: int = 10) -> Dict:
        url = f"{self.base_url}/everything"
        params = {
            "apiKey": self.api_key,
            "sources": sources,
            "pageSize": page_size
        }
        
        response = requests.get(url, params=params)
        response.raise_for_status()
        return response.json()
    
    def get_news_sources(self, category: Optional[str] = None, 
                        language: str = "en", country: str = "us") -> Dict:
        url = f"{self.base_url}/sources"
        params = {
            "apiKey": self.api_key,
            "language": language,
            "country": country
        }
        
        if category:
            params["category"] = category
        
        response = requests.get(url, params=params)
        response.raise_for_status()
        return response.json()
    
    def format_articles(self, news_data: Dict) -> str:
        if "articles" not in news_data:
            return "No articles found"
        
        articles = news_data["articles"]
        total_results = news_data.get("totalResults", len(articles))
        
        result = f"Found {total_results} articles:\n\n"
        
        for i, article in enumerate(articles, 1):
            title = article.get("title", "No title")
            source = article.get("source", {}).get("name", "Unknown source")
            published_at = article.get("publishedAt", "")
            description = article.get("description", "No description available")
            url = article.get("url", "")
            
            if published_at:
                try:
                    pub_date = datetime.fromisoformat(published_at.replace('Z', '+00:00'))
                    formatted_date = pub_date.strftime("%Y-%m-%d %H:%M UTC")
                except:
                    formatted_date = published_at
            else:
                formatted_date = "Unknown date"
            
            result += f"{i}. {title}\n"
            result += f"Source: {source}\n"
            result += f"Published: {formatted_date}\n"
            result += f"Description: {description}\n"
            if url:
                result += f"URL: {url}\n"
            result += "\n"
        
        return result.strip()
    
    def format_sources(self, sources_data: Dict) -> str:
        if "sources" not in sources_data:
            return "No sources found"
        
        sources = sources_data["sources"]
        
        result = f"Available news sources ({len(sources)}):\n\n"
        
        for source in sources:
            name = source.get("name", "Unknown")
            description = source.get("description", "No description")
            category = source.get("category", "Unknown")
            language = source.get("language", "Unknown")
            country = source.get("country", "Unknown")
            
            result += f"• {name}\n"
            result += f"  Category: {category.title()}\n"
            result += f"  Language: {language.upper()}, Country: {country.upper()}\n"
            result += f"  Description: {description}\n\n"
        
        return result.strip()