"""
快速演示脚本 - 直接使用SQLite数据库
Quick Demo Script - Direct SQLite version (bypasses config.yaml)
"""
import sqlite3
import requests
from bs4 import BeautifulSoup
import json
import time
import google.generativeai as genai

# Gemini配置
GEMINI_API_KEY = "AIzaSyB-nYIPZjp6aEg7BJI9JrAPAw5ehL2e-Bs"
GEMINI_MODEL = "gemini-2.5-flash"

# K12教育分析提示词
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

现在请分析以下文章:
"""

def fetch_article_content(url):
    """抓取文章内容"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(url, headers=headers, timeout=30)
        response.encoding = response.apparent_encoding
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 尝试找到内容容器
        content_div = soup.find('div', {'id': 'js_content'})
        if content_div:
            return str(content_div)
        
        content_div = soup.find('div', class_='rich_media_content')
        if content_div:
            return str(content_div)
        
        return None
    except Exception as e:
        print(f"  ✗ 抓取失败: {e}")
        return None

def clean_html(html):
    """清理HTML获取纯文本"""
    soup = BeautifulSoup(html, 'html.parser')
    for script in soup(['script', 'style', 'iframe']):
        script.decompose()
    text = soup.get_text()
    lines = (line.strip() for line in text.splitlines())
    chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
    text = ' '.join(chunk for chunk in chunks if chunk)
    return text

def analyze_article(article_data):
    """使用Gemini分析文章"""
    try:
        genai.configure(api_key=GEMINI_API_KEY)
        model = genai.GenerativeModel(GEMINI_MODEL)
        
        content_text = clean_html(article_data['content'])
        input_data = {
            "url": article_data['url'],
            "title": article_data['title'],
            "publish_date": article_data['publish_date'],
            "content": content_text[:8000]
        }
        
        prompt = ANALYSIS_PROMPT + "\n" + json.dumps(input_data, ensure_ascii=False, indent=2)
        response = model.generate_content(prompt)
        result_text = response.text
        
        # 提取JSON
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
        
        return json.loads(json_text)
    except Exception as e:
        print(f"  ✗ 分析失败: {e}")
        return None

def quick_demo_sqlite(num_articles=5):
    """直接在SQLite上运行演示"""
    db_path = 'db.db'
    
    print("=" * 70)
    print("AI文章分析 - 快速演示 (SQLite版本)")
    print("=" * 70)
    print()
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 获取未抓取内容的文章
        cursor.execute("""
            SELECT id, title, url, created_at 
            FROM articles 
            WHERE url IS NOT NULL 
            AND url != '' 
            AND (content_fetched IS NULL OR content_fetched = 0)
            LIMIT ?
        """, (num_articles,))
        
        articles = cursor.fetchall()
        
        if not articles:
            print("❌ 没有找到需要处理的文章")
            conn.close()
            return False
        
        print(f"✓ 找到 {len(articles)} 篇文章待处理\n")
        
        for i, article in enumerate(articles, 1):
            article_id, title, url, created_at = article
            
            print(f"\n{'='*70}")
            print(f"处理文章 {i}/{len(articles)}")
            print(f"{'='*70}")
            print(f"标题: {title}")
            print(f"URL: {url[:80]}...")
            print()
            
            # 步骤1: 抓取内容
            print("步骤1/2: 抓取文章内容...")
            content = fetch_article_content(url)
            
            if not content:
                print("  ✗ 跳过此文章")
                continue
            
            print(f"  ✓ 内容抓取成功 ({len(content)} 字符)")
            
            # 更新content_fetched
            cursor.execute("""
                UPDATE articles 
                SET content = ?, content_fetched = 1 
                WHERE id = ?
            """, (content, article_id))
            conn.commit()
            
            time.sleep(2)  # 避免请求过快
            
            # 步骤2: AI分析
            print("步骤2/2: 使用Gemini AI分析...")
            
            article_data = {
                'url': url,
                'title': title,
                'publish_date': created_at or '',
                'content': content
            }
            
            result = analyze_article(article_data)
            
            if result:
                print("  ✓ AI分析完成")
                
                # 保存分析结果
                scoring = result.get('scoring', {})
                cursor.execute("""
                    UPDATE articles SET
                        analyzed = 1,
                        school_name = ?,
                        content_theme = ?,
                        target_audience = ?,
                        content_format_suggestion = ?,
                        keywords = ?,
                        summary = ?,
                        potential_value = ?,
                        theme_importance_score = ?,
                        insight_depth_score = ?,
                        uniqueness_score = ?,
                        final_score = ?,
                        score_rationale = ?,
                        analysis_date = datetime('now')
                    WHERE id = ?
                """, (
                    result.get('school_name', ''),
                    result.get('content_theme', ''),
                    json.dumps(result.get('target_audience', []), ensure_ascii=False),
                    result.get('content_format_suggestion', ''),
                    json.dumps(result.get('keywords', []), ensure_ascii=False),
                    result.get('summary', ''),
                    result.get('potential_value_for_k12_company', ''),
                    scoring.get('theme_importance_score', 0),
                    scoring.get('insight_depth_score', 0),
                    scoring.get('uniqueness_score', 0),
                    scoring.get('final_score', 0),
                    scoring.get('score_rationale', ''),
                    article_id
                ))
                conn.commit()
                
                print()
                print("分析结果:")
                print(f"  学校: {result.get('school_name', '未识别')}")
                print(f"  主题: {result.get('content_theme', '未分类')}")
                print(f"  综合得分: {scoring.get('final_score', 0)}/100")
                print(f"  主题重要性: {scoring.get('theme_importance_score', 0)}/10")
                print(f"  洞察深度: {scoring.get('insight_depth_score', 0)}/10")
                print(f"  内容稀缺性: {scoring.get('uniqueness_score', 0)}/10")
                print(f"  评分理由: {scoring.get('score_rationale', '无')}")
            
            time.sleep(3)  # API限流
        
        conn.close()
        
        print(f"\n{'='*70}")
        print(f"✅ 演示完成！已处理 {len(articles)} 篇文章")
        print(f"{'='*70}")
        print()
        print("现在访问仪表盘应该可以看到数据了！")
        print("仪表盘地址: http://localhost:8001/static/dashboard.html")
        print()
        
        return True
        
    except Exception as e:
        print(f"❌ 演示过程出错: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    import sys
    
    num = 3  # 默认处理3篇（减少以节省时间）
    if len(sys.argv) > 1:
        try:
            num = int(sys.argv[1])
        except:
            pass
    
    print(f"将处理 {num} 篇文章作为演示\n")
    print("这可能需要几分钟时间，请耐心等待...\n")
    
    success = quick_demo_sqlite(num)
    
    if not success:
        print("\n演示脚本执行失败")
        sys.exit(1)
