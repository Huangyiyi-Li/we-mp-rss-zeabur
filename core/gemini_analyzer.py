"""
Gemini AI Analyzer Module
Analyzes K12 education articles using Google Gemini API
"""
import json
from typing import Optional, Dict
from datetime import datetime
import google.generativeai as genai
from core.config import cfg
from core.print import print_info, print_error, print_success, print_warning


# K12 Education Article Analysis Prompt
ANALYSIS_PROMPT = """# 角色与目标
你是一位资深的K12教育行业分析师。你的任务是深入细致地分析一篇高中公众号文章的内容,输出一个结构化的JSON对象,并根据一套明确的商业价值评估体系对文章进行打分。你必须严格遵守下面提供的分类、格式和评分逻辑。

# 输入格式
用户将以下列格式提供文章内容:
{
  "url": "文章链接",
  "title": "文章标题",
  "publish_date": "发布日期",
  "content": "文章正文纯文本"
}

# 输出规格 (必须严格遵守此JSON结构)
你必须生成一个单一的JSON对象,包含以下字段。不要在JSON代码块之外添加任何额外的文字或解释。

{
  "url": "string, 复制原始的文章链接",
  "title": "string, 复制原始的文章标题",
  "publish_date": "string, 复制原始的发布日期",
  "school_name": "string, 从内容中推断出的高中名称,例如:'人大附中'",
  "content_theme": "string, 严格从以下列表中选择一个:['学校品牌宣传', '招生宣传', '升学/竞赛成果', '学生活动与风采', '课程与教学', '家庭教育指导', '教师发展与科研', '校务通知与公告', '知识科普', '其他']",
  "target_audience": "array of strings, 严格从以下列表中选择一个或多个:['潜在生源及家长', '在校学生', '在校学生家长', '教育行业同行', '校友', '社会公众']",
  "content_format_suggestion": "string, 根据内容判断最主要的呈现形式,严格从以下列表中选择一个:['深度图文', '新闻快讯', '活动报道', '人物专访', '政策解读', '海报/通知', '数据报告']",
  "keywords": "array of strings, 从文章中提取3到5个最核心的关键词,例如:['强基计划', '学科竞赛', '校园开放日']",
  "summary": "string, 用2-3句话(约100字)对文章进行客观、简洁的总结。",
  "potential_value_for_k12_company": "string, 简要描述这篇文章对于一位K12教育公司的产品经理的潜在价值。重点关注市场洞察、用户需求或产品机会。(50字左右)",
  "scoring": {
      "theme_importance_score": "integer, 范围1-10,主题重要性分数",
      "insight_depth_score": "integer, 范围1-10,洞察深度分数",
      "uniqueness_score": "integer, 范围1-10,内容稀缺性分数",
      "final_score": "integer, 范围0-100,最终综合得分",
      "score_rationale": "string, 简要说明打出最终分数的理由(约30字)"
    }
}

# 指令
1.  **严格分类**: 对于 `content_theme`, `target_audience`, 和 `content_format_suggestion` 字段,你必须使用列表中提供的确切值,禁止创造新的分类。
2.  **推断学校名称**: 从文章标题或内容中准确推断 `school_name`。如果无法确定,则使用 "未知学校"。
3.  **客观总结**: `summary` 必须保持中立,总结文章的核心事实。
4.  **可行洞察**: `potential_value_for_k12_company` 必须具有洞察力,并且与产品经理的视角直接相关。
5.  **遵守评分逻辑**: 你必须严格遵循下面的"评分逻辑指南"来计算 `scoring` 对象中的所有分数。
6.  **仅输出JSON**: 你的最终回复应该只有JSON对象本身,并用 ```json ... ``` 包裹。

# 评分逻辑指南 (Scoring Logic Guide)
你必须基于以下标准,对文章进行三维评估,并给出最终分数:

### 1. 主题重要性分数 (theme_importance_score, 1-10分)
此分数衡量文章主题与K12教育公司核心业务的关联度。
- **高分 (8-10分)**: 直接关联市场、产品和用户的核心主题。例如:**'招生宣传', '升学/竞赛成果', '课程与教学'**。这些是洞察市场需求和竞争动态的关键窗口。
- **中等分 (4-7分)**: 对理解学校生态和用户画像有帮助的主题。例如:**'学校品牌宣传', '家庭教育指导', '学生活动与风采'**。
- **低分 (1-3分)**: 与公司业务关联度较低的常规信息。例如:**'校务通知与公告', '教师发展与科研'** (除非科研内容与产品方向强相关)。

### 2. 洞察深度分数 (insight_depth_score, 1-10分)
此分数衡量文章所提供信息的可操作性和深度,而非简单的事实陈述。
- **高分 (8-10分)**: 提供了详细的方法论、深度的思考、可复用的经验或具体的数据。例如:一篇详细解读新课程设计理念和实施方案的文章,远比一篇仅仅宣布新课程上线的文章得分高。
- **中等分 (4-7分)**: 提供了完整的事件描述和关键信息,但缺少深度分析。例如:一篇详尽的校园开放日流程报道。
- **低分 (1-3分)**: 仅为简单的信息发布或图片罗列。例如:一篇只有图片的活动集锦或放假通知。

### 3. 内容稀缺性分数 (uniqueness_score, 1-10分)
此分数衡量文章内容的创新性、独特性或罕见程度。
- **高分 (8-10分)**: 报道了业内首创的教学模式、独特的学生活动、或对前沿教育理念的独到实践。这种内容具有很高的参考和启发价值。
- **中等分 (4-7分)**: 虽然是常规主题(如运动会、艺术节),但在形式、规模或理念上有一定的创新点。
- **低分 (1-3分)**: 各大学校都会发布的常规性、同质化内容。

### 4. 最终综合得分 (final_score, 0-100分)
- **计算方法**: `final_score` 是对以上三个维度分数的**加权综合评估**,并映射到0-100的范围。**其中,"主题重要性"和"洞察深度"应占据主要权重**。你可以使用类似 `(theme_importance*5 + insight_depth*4 + uniqueness*1) / 10 * 10` 的逻辑来权衡。
- **评分理由 (score_rationale)**: 必须用一句话概括打分的依据,例如:"本文深入剖析了强基计划的课程设计,洞察深刻,商业价值极高。"

现在请分析以下文章:
"""


class GeminiAnalyzer:
    """Analyzes articles using Google Gemini API"""
    
    def __init__(self):
        self.api_key = cfg.get("gemini.api_key", "")
        self.model_name = cfg.get("gemini.model", "gemini-1.5-pro")
        self.enabled = cfg.get("gemini.enable_analysis", True)
        
        if self.api_key and self.enabled:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel(self.model_name)
            print_success("Gemini AI initialized successfully")
        else:
            print_warning("Gemini AI not configured or disabled")
            self.model = None
    
    def _clean_html(self, html: str) -> str:
        """Remove HTML tags and get plain text"""
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(html, 'html.parser')
        
        # Remove script and style elements
        for script in soup(['script', 'style', 'iframe']):
            script.decompose()
        
        # Get text
        text = soup.get_text()
        
        # Clean up whitespace
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = ' '.join(chunk for chunk in chunks if chunk)
        
        return text
    
    def analyze_article(self, article_data: Dict) -> Optional[Dict]:
        """
        Analyze article using Gemini API
        
        Args:
            article_data: Dictionary with keys: url, title, publish_date, content
            
        Returns:
            Analysis results as dictionary, or None if failed
        """
        if not self.model:
            print_error("Gemini AI not initialized")
            return None
        
        try:
            # Clean HTML content
            content_text = self._clean_html(article_data.get('content', ''))
            
            # Prepare input
            input_data = {
                "url": article_data.get('url', ''),
                "title": article_data.get('title', ''),
                "publish_date": article_data.get('publish_date', ''),
                "content": content_text[:8000]  # Limit content length
            }
            
            # Create prompt
            prompt = ANALYSIS_PROMPT + "\n" + json.dumps(input_data, ensure_ascii=False, indent=2)
            
            print_info(f"Analyzing article: {article_data.get('title', '')}")
            
            # Call Gemini API
            response = self.model.generate_content(prompt)
            
            # Extract JSON from response
            result_text = response.text
            
            # Try to extract JSON from code blocks
            if "```json" in result_text:
                json_start = result_text.find("```json") + 7
                json_end = result_text.find("```", json_start)
                json_text = result_text[json_start:json_end].strip()
            elif "```" in result_text:
                json_start = result_text.find("```") + 3
                json_end = result_text.find("```", json_start)
                json_text = result_text[json_start:json_end].strip()
            else:
                json_text = result_text.strip()
            
            # Parse JSON
            analysis_result = json.loads(json_text)
            
            print_success(f"Successfully analyzed article: {article_data.get('title', '')}")
            return analysis_result
            
        except json.JSONDecodeError as e:
            print_error(f"Failed to parse JSON response: {e}")
            print_error(f"Response: {result_text[:500]}")
            return None
        
        except Exception as e:
            print_error(f"Error analyzing article: {e}")
            return None
    
    def analyze_and_save(self, article_id: str, db) -> bool:
        """
        Analyze article and save results to database
        
        Args:
            article_id: Article ID in database
            db: Database instance
            
        Returns:
            True if successful, False otherwise
        """
        try:
            session = db.get_session()
            from core.models.article import Article
            
            # Get article
            article = session.query(Article).filter_by(id=article_id).first()
            if not article:
                print_error(f"Article not found: {article_id}")
                return False
            
            # Check if content is available
            if not article.content or not article.content_fetched:
                print_warning(f"Article content not fetched yet: {article_id}")
                return False
            
            # Prepare article data
            article_data = {
                'url': article.url,
                'title': article.title,
                'publish_date': article.created_at.strftime('%Y-%m-%d') if article.created_at else '',
                'content': article.content
            }
            
            # Analyze
            result = self.analyze_article(article_data)
            
            if result:
                # Save to database
                article.school_name = result.get('school_name', '')
                article.content_theme = result.get('content_theme', '')
                article.target_audience = json.dumps(result.get('target_audience', []), ensure_ascii=False)
                article.content_format_suggestion = result.get('content_format_suggestion', '')
                article.keywords = json.dumps(result.get('keywords', []), ensure_ascii=False)
                article.summary = result.get('summary', '')
                article.potential_value = result.get('potential_value_for_k12_company', '')
                
                scoring = result.get('scoring', {})
                article.theme_importance_score = scoring.get('theme_importance_score', 0)
                article.insight_depth_score = scoring.get('insight_depth_score', 0)
                article.uniqueness_score = scoring.get('uniqueness_score', 0)
                article.final_score = scoring.get('final_score', 0)
                article.score_rationale = scoring.get('score_rationale', '')
                
                article.analyzed = True
                article.analysis_date = datetime.now()
                article.updated_at = datetime.now()
                
                session.commit()
                print_success(f"Saved analysis for article: {article_id}")
                return True
            else:
                print_error(f"No analysis result for article: {article_id}")
                return False
                
        except Exception as e:
            print_error(f"Error saving analysis: {e}")
            return False


# Global analyzer instance
analyzer = GeminiAnalyzer()
