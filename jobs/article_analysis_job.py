"""
Article Analysis Background Job
Automatically analyzes articles using Gemini AI
"""
from core.db import DB
from core.models.article import Article
from core.gemini_analyzer import analyzer
from core.print import print_info, print_success, print_error
import time


def analyze_articles_job():
    """Background job to analyze articles with Gemini AI"""
    try:
        print_info("Starting article analysis job...")
        
        session = DB.get_session()
        
        # Get articles that need analysis
        # Only analyze articles that have content but haven't been analyzed yet
        articles = session.query(Article).filter(
            Article.content_fetched == True,
            Article.analyzed == False,
            Article.content != None,
            Article.content != ''
        ).limit(20).all()  # Process 20 at a time to avoid API limits
        
        if not articles:
            print_info("No articles need analysis")
            return
        
        print_info(f"Found {len(articles)} articles to analyze")
        
        # Process articles one by one
        success_count = 0
        failed_count = 0
        
        for article in articles:
            try:
                success = analyzer.analyze_and_save(article.id, DB)
                if success:
                    success_count += 1
                else:
                    failed_count += 1
                
                # Add delay between API calls to avoid rate limiting
                time.sleep(3)
                
            except Exception as e:
                print_error(f"Error analyzing article {article.id}: {e}")
                failed_count += 1
        
        print_success(f"Analysis job complete: {success_count} succeeded, {failed_count} failed")
        
    except Exception as e:
        print_error(f"Error in analysis job: {e}")


if __name__ == "__main__":
    analyze_articles_job()
