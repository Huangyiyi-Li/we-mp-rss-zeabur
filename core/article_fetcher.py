"""
Article Content Fetcher Module
Fetches full article content from WeChat article URLs stored in the database
"""
import requests
from bs4 import BeautifulSoup
from typing import Optional, Dict
import time
from core.config import cfg
from core.print import print_info, print_error, print_success, print_warning


class ArticleContentFetcher:
    """Fetches article content from WeChat URLs"""
    
    def __init__(self):
        self.user_agent = cfg.get("user_agent", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': self.user_agent,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        })
    
    def fetch_content(self, url: str, retry: int = 3) -> Optional[str]:
        """
        Fetch full article content from WeChat URL
        
        Args:
            url: Article URL
            retry: Number of retries on failure
            
        Returns:
            Article content as HTML string, or None if failed
        """
        if not url or not url.startswith('http'):
            print_warning(f"Invalid URL: {url}")
            return None
            
        for attempt in range(retry):
            try:
                print_info(f"Fetching content from: {url} (attempt {attempt + 1}/{retry})")
                
                response = self.session.get(url, timeout=30)
                response.raise_for_status()
                response.encoding = response.apparent_encoding
                
                # Parse HTML
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # Try to find article content
                # WeChat articles usually have content in these containers
                content = None
                
                # Method 1: Look for rich_media_content
                content_div = soup.find('div', {'id': 'js_content'})
                if content_div:
                    content = str(content_div)
                    print_success(f"Successfully fetched content (method 1)")
                    return content
                
                # Method 2: Look for other common containers
                content_div = soup.find('div', class_='rich_media_content')
                if content_div:
                    content = str(content_div)
                    print_success(f"Successfully fetched content (method 2)")
                    return content
                
                # Method 3: Try to extract body content
                body = soup.find('body')
                if body:
                    # Remove scripts and styles
                    for script in body(['script', 'style']):
                        script.decompose()
                    content = str(body)
                    print_warning(f"Fetched full body content (fallback method)")
                    return content
                
                print_warning(f"Could not find article content container in HTML")
                return None
                
            except requests.exceptions.RequestException as e:
                print_error(f"Request error on attempt {attempt + 1}: {e}")
                if attempt < retry - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
                else:
                    print_error(f"Failed to fetch content after {retry} attempts")
                    return None
            
            except Exception as e:
                print_error(f"Unexpected error: {e}")
                return None
        
        return None
    
    def fetch_and_save(self, article_id: str, url: str, db) -> bool:
        """
        Fetch article content and save to database
        
        Args:
            article_id: Article ID in database
            url: Article URL
            db: Database instance
            
        Returns:
            True if successful, False otherwise
        """
        try:
            content = self.fetch_content(url)
            
            if content:
                # Update article in database
                session = db.get_session()
                from core.models.article import Article
                from datetime import datetime
                
                article = session.query(Article).filter_by(id=article_id).first()
                if article:
                    article.content = content
                    article.content_fetched = True
                    article.updated_at = datetime.now()
                    session.commit()
                    print_success(f"Saved content for article: {article_id}")
                    return True
                else:
                    print_error(f"Article not found: {article_id}")
                    return False
            else:
                print_error(f"No content fetched for article: {article_id}")
                return False
                
        except Exception as e:
            print_error(f"Error saving content: {e}")
            return False
    
    def batch_fetch(self, articles: list, db, delay: float = 1.0) -> Dict[str, int]:
        """
        Batch fetch content for multiple articles
        
        Args:
            articles: List of article objects
            db: Database instance
            delay: Delay between requests in seconds
            
        Returns:
            Dictionary with success/failure counts
        """
        results = {'success': 0, 'failed': 0, 'skipped': 0}
        
        for article in articles:
            # Skip if already fetched
            if article.content_fetched:
                results['skipped'] += 1
                continue
            
            # Skip if no URL
            if not article.url:
                results['skipped'] += 1
                continue
            
            success = self.fetch_and_save(article.id, article.url, db)
            
            if success:
                results['success'] += 1
            else:
                results['failed'] += 1
            
            # Delay between requests to avoid rate limiting
            if delay > 0:
                time.sleep(delay)
        
        print_info(f"Batch fetch complete: {results}")
        return results


# Global fetcher instance
fetcher = ArticleContentFetcher()
