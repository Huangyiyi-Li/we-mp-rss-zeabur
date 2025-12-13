from  .base import Base,Column,String,Integer,DateTime,Text,DATA_STATUS,Boolean
class ArticleBase(Base):
    __tablename__ = 'articles'
    id = Column(String(255), primary_key=True)
    mp_id = Column(String(255))
    title = Column(String(1000))
    pic_url = Column(String(500))
    url=Column(String(500))
    description=Column(Text)
    status = Column(Integer,default=1)
    publish_time = Column(Integer,index=True)
    created_at = Column(DateTime)
    updated_at = Column(DateTime)  
    is_export = Column(Integer)
    
    # New fields for AI analysis
    content_fetched = Column(Boolean, default=False)
    analyzed = Column(Boolean, default=False)
    school_name = Column(String(500))
    content_theme = Column(String(255))
    target_audience = Column(Text)  # JSON array stored as text
    content_format_suggestion = Column(String(255))
    keywords = Column(Text)  # JSON array stored as text
    summary = Column(Text)
    potential_value = Column(Text)
    theme_importance_score = Column(Integer)
    insight_depth_score = Column(Integer)
    uniqueness_score = Column(Integer)
    final_score = Column(Integer)
    score_rationale = Column(Text)
    analysis_date = Column(DateTime)
    
class Article(ArticleBase):
    content = Column(Text)

