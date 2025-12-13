"""
Article Content Fetching Background Job
Automatically fetches article content for articles that haven't been fetched yet
"""
from core.db import DB
from core.models.article import Article
from core.article_fetcher import fetcher
from core.print import print_info, print_success, print_error


def fetch_article_content_job():
    """Background job to fetch article content"""
    try:
        print_info("Starting article content fetching job...")
        
        session = DB.get_session()
        
        # Get articles that need content fetching
        # Only fetch articles that have URLs but haven't been fetched yet
        articles = session.query(Article).filter(
            Article.content_fetched == False,
            Article.url != None,
            Article.url != ''
        ).limit(50).all()  # Process 50 at a time to avoid overload
        
        if not articles:
            print_info("No articles need content fetching")
            return
        
        print_info(f"Found {len(articles)} articles to fetch content for")
        
        # Batch fetch with 2 second delay between requests
        results = fetcher.batch_fetch(articles, DB, delay=2.0)
        
        print_success(f"Content fetching job complete: {results}")
        
    except Exception as e:
        print_error(f"Error in content fetching job: {e}")


if __name__ == "__main__":
    fetch_article_content_job()
