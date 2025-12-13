"""
Article Analysis API Endpoints
Provides REST API for accessing analyzed article data
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
import json

from core.db import DB
from core.models.article import Article
from core.article_fetcher import fetcher
from core.gemini_analyzer import analyzer
from core.print import print_info, print_error

router = APIRouter(prefix="/api/analysis", tags=["Article Analysis"])


def get_db():
    """Get database session"""
    session = DB.get_session()
    try:
        yield session
    finally:
        pass


@router.get("/articles")
async def get_analyzed_articles(
    db: Session = Depends(get_db),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    theme: Optional[str] = None,
    school: Optional[str] = None,
    min_score: Optional[int] = Query(None, ge=0, le=100),
    analyzed_only: bool = True,
    sort_by: str = Query("final_score", regex="^(final_score|analysis_date|publish_time)$"),
    sort_order: str = Query("desc", regex="^(asc|desc)$")
):
    """
    Get paginated list of analyzed articles with filters
    
    Args:
        page: Page number (starting from 1)
        page_size: Number of items per page
        theme: Filter by content theme
        school: Filter by school name (partial match)
        min_score: Minimum final score
        analyzed_only: Only return analyzed articles
        sort_by: Sort field (final_score, analysis_date, publish_time)
        sort_order: Sort order (asc, desc)
    """
    try:
        # Build query
        query = db.query(Article)
        
        if analyzed_only:
            query = query.filter(Article.analyzed == True)
        
        if theme:
            query = query.filter(Article.content_theme == theme)
        
        if school:
            query = query.filter(Article.school_name.like(f"%{school}%"))
        
        if min_score is not None:
            query = query.filter(Article.final_score >= min_score)
        
        # Apply sorting
        sort_field = getattr(Article, sort_by)
        if sort_order == "desc":
            query = query.order_by(sort_field.desc())
        else:
            query = query.order_by(sort_field.asc())
        
        # Get total count
        total = query.count()
        
        # Apply pagination
        offset = (page - 1) * page_size
        articles = query.offset(offset).limit(page_size).all()
        
        # Format results
        results = []
        for article in articles:
            results.append({
                "id": article.id,
                "title": article.title,
                "url": article.url,
                "pic_url": article.pic_url,
                "school_name": article.school_name,
                "content_theme": article.content_theme,
                "target_audience": json.loads(article.target_audience) if article.target_audience else [],
                "content_format_suggestion": article.content_format_suggestion,
                "keywords": json.loads(article.keywords) if article.keywords else [],
                "summary": article.summary,
                "potential_value": article.potential_value,
                "theme_importance_score": article.theme_importance_score,
                "insight_depth_score": article.insight_depth_score,
                "uniqueness_score": article.uniqueness_score,
                "final_score": article.final_score,
                "score_rationale": article.score_rationale,
                "publish_time": article.publish_time,
                "analysis_date": article.analysis_date.isoformat() if article.analysis_date else None,
            })
        
        return {
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": (total + page_size - 1) // page_size,
            "items": results
        }
        
    except Exception as e:
        print_error(f"Error getting analyzed articles: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/article/{article_id}")
async def get_article_analysis(
    article_id: str,
    db: Session = Depends(get_db)
):
    """Get detailed analysis for a single article"""
    try:
        article = db.query(Article).filter_by(id=article_id).first()
        
        if not article:
            raise HTTPException(status_code=404, detail="Article not found")
        
        return {
            "id": article.id,
            "title": article.title,
            "url": article.url,
            "pic_url": article.pic_url,
            "description": article.description,
            "content": article.content if article.content_fetched else None,
            "content_fetched": article.content_fetched,
            "analyzed": article.analyzed,
            "school_name": article.school_name,
            "content_theme": article.content_theme,
            "target_audience": json.loads(article.target_audience) if article.target_audience else [],
            "content_format_suggestion": article.content_format_suggestion,
            "keywords": json.loads(article.keywords) if article.keywords else [],
            "summary": article.summary,
            "potential_value": article.potential_value,
            "theme_importance_score": article.theme_importance_score,
            "insight_depth_score": article.insight_depth_score,
            "uniqueness_score": article.uniqueness_score,
            "final_score": article.final_score,
            "score_rationale": article.score_rationale,
            "publish_time": article.publish_time,
            "created_at": article.created_at.isoformat() if article.created_at else None,
            "analysis_date": article.analysis_date.isoformat() if article.analysis_date else None,
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print_error(f"Error getting article analysis: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stats")
async def get_analysis_stats(db: Session = Depends(get_db)):
    """Get statistics about analyzed articles"""
    try:
        # Total articles
        total_articles = db.query(Article).count()
        
        # Analyzed articles
        analyzed_count = db.query(Article).filter(Article.analyzed == True).count()
        
        # Content fetched
        content_fetched_count = db.query(Article).filter(Article.content_fetched == True).count()
        
        # Average scores
        from sqlalchemy import func
        avg_scores = db.query(
            func.avg(Article.final_score).label('avg_final'),
            func.avg(Article.theme_importance_score).label('avg_theme'),
            func.avg(Article.insight_depth_score).label('avg_insight'),
            func.avg(Article.uniqueness_score).label('avg_uniqueness')
        ).filter(Article.analyzed == True).first()
        
        # Theme distribution
        theme_dist = db.query(
            Article.content_theme,
            func.count(Article.id).label('count')
        ).filter(
            Article.analyzed == True
        ).group_by(Article.content_theme).all()
        
        theme_distribution = {theme: count for theme, count in theme_dist if theme}
        
        # School distribution (top 10)
        school_dist = db.query(
            Article.school_name,
            func.count(Article.id).label('count')
        ).filter(
            Article.analyzed == True,
            Article.school_name != None,
            Article.school_name != ''
        ).group_by(Article.school_name).order_by(func.count(Article.id).desc()).limit(10).all()
        
        school_distribution = {school: count for school, count in school_dist if school}
        
        # Score distribution (by range)
        score_ranges = {
            "0-20": 0, "21-40": 0, "41-60": 0, "61-80": 0, "81-100": 0
        }
        analyzed_articles = db.query(Article).filter(
            Article.analyzed == True,
            Article.final_score != None
        ).all()
        for article in analyzed_articles:
            score = article.final_score
            if score <= 20: score_ranges["0-20"] += 1
            elif score <= 40: score_ranges["21-40"] += 1
            elif score <= 60: score_ranges["41-60"] += 1
            elif score <= 80: score_ranges["61-80"] += 1
            else: score_ranges["81-100"] += 1
            
        return {
            "total_articles": total_articles,
            "analyzed_count": analyzed_count,
            "content_fetched_count": content_fetched_count,
            "pending_content_fetch": total_articles - content_fetched_count,
            "pending_analysis": content_fetched_count - analyzed_count,
            "average_scores": {
                "final_score": round(avg_scores.avg_final, 2) if avg_scores and avg_scores.avg_final else 0,
                "theme_importance": round(avg_scores.avg_theme, 2) if avg_scores and avg_scores.avg_theme else 0,
                "insight_depth": round(avg_scores.avg_insight, 2) if avg_scores and avg_scores.avg_insight else 0,
                "uniqueness": round(avg_scores.avg_uniqueness, 2) if avg_scores and avg_scores.avg_uniqueness else 0,
            },
            "theme_distribution": theme_distribution,
            "school_distribution": school_distribution,
            "score_distribution": score_ranges
        }


        school_dist = db.query(
            Article.school_name,
            func.count(Article.id).label('count')
        ).filter(
            Article.analyzed == True,
            Article.school_name != None,
            Article.school_name != ''
        ).group_by(Article.school_name).order_by(func.count(Article.id).desc()).limit(10).all()
        
        school_distribution = {school: count for school, count in school_dist if school}
        
        # Score distribution (by range)
        score_ranges = {
            "0-20": 0,
            "21-40": 0,
            "41-60": 0,
            "61-80": 0,
            "81-100": 0
        }
        
        analyzed_articles = db.query(Article).filter(
            Article.analyzed == True,
            Article.final_score != None
        ).all()
        
        for article in analyzed_articles:
            score = article.final_score
            if score <= 20:
                score_ranges["0-20"] += 1
            elif score <= 40:
                score_ranges["21-40"] += 1
            elif score <= 60:
                score_ranges["41-60"] += 1
            elif score <= 80:
                score_ranges["61-80"] += 1
            else:
                score_ranges["81-100"] += 1
        
        return {
            "total_articles": total_articles,
            "analyzed_count": analyzed_count,
            "content_fetched_count": content_fetched_count,
            "pending_content_fetch": total_articles - content_fetched_count,
            "pending_analysis": content_fetched_count - analyzed_count,
            "average_scores": {
                "final_score": round(avg_scores.avg_final, 2) if avg_scores.avg_final else 0,
                "theme_importance": round(avg_scores.avg_theme, 2) if avg_scores.avg_theme else 0,
                "insight_depth": round(avg_scores.avg_insight, 2) if avg_scores.avg_insight else 0,
                "uniqueness": round(avg_scores.avg_uniqueness, 2) if avg_scores.avg_uniqueness else 0,
            },
            "theme_distribution": theme_distribution,
            "school_distribution": school_distribution,
            "score_distribution": score_ranges
        }
        
    except Exception as e:
        print_error(f"Error getting stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/trigger/{article_id}")
async def trigger_analysis(
    article_id: str,
    db: Session = Depends(get_db)
):
    """Manually trigger analysis for a specific article"""
    try:
        article = db.query(Article).filter_by(id=article_id).first()
        
        if not article:
            raise HTTPException(status_code=404, detail="Article not found")
        
        if not article.content_fetched:
            raise HTTPException(status_code=400, detail="Article content not fetched yet")
        
        success = analyzer.analyze_and_save(article_id, DB)
        
        if success:
            return {"status": "success", "message": "Article analyzed successfully"}
        else:
            raise HTTPException(status_code=500, detail="Failed to analyze article")
        
    except HTTPException:
        raise
    except Exception as e:
        print_error(f"Error triggering analysis: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/fetch-content/{article_id}")
async def fetch_article_content(
    article_id: str,
    db: Session = Depends(get_db)
):
    """Manually fetch content for a specific article"""
    try:
        article = db.query(Article).filter_by(id=article_id).first()
        
        if not article:
            raise HTTPException(status_code=404, detail="Article not found")
        
        if not article.url:
            raise HTTPException(status_code=400, detail="Article has no URL")
        
        success = fetcher.fetch_and_save(article_id, article.url, DB)
        
        if success:
            return {"status": "success", "message": "Article content fetched successfully"}
        else:
            raise HTTPException(status_code=500, detail="Failed to fetch article content")
        
    except HTTPException:
        raise
    except Exception as e:
        print_error(f"Error fetching content: {e}")
        raise HTTPException(status_code=500, detail=str(e))
