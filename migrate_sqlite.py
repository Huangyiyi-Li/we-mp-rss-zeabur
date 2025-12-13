"""
Direct SQLite Database Migration Script
直接在SQLite数据库上运行迁移（绕过配置文件）
"""
import sqlite3
import os

from core.config import cfg

def migrate_sqlite_directly():
    """直接迁移SQLite数据库"""
    # 从配置获取数据库路径
    con_str = cfg.get('db')
    if not con_str or not con_str.startswith('sqlite:///'):
        # 如果未设置或者是默认值（为了兼容本地没有设置env的情况），尝试读取 ./db.db
        if os.path.exists('db.db'):
            db_path = 'db.db'
            print(f"⚠️ 未检测到有效 SQLite 配置，尝试使用默认路径: {db_path}")
        else:
            print(f"❌ 非 SQLite 数据库配置或未找到数据库: {con_str}")
            return False
    else:
        db_path = con_str[10:]
    
    # 支持绝对路径（去除可能的 Windows转义问题，虽然 Linux 下通常不需要）
    if ':/' not in db_path and not db_path.startswith('/'):
        # 相对路径
        pass
        
    if not os.path.exists(db_path):
        print(f"❌ 数据库文件不存在: {db_path}")
        # 尝试创建空数据库？不，应该让 init_sys 创建。
        # 但如果是迁移，说明期望已有数据。
        return False
    
    print(f"✓ 找到数据库文件: {db_path}")
    print(f"  配置连接串: {con_str}")
    try:
        print(f"  文件大小: {os.path.getsize(db_path) / 1024 / 1024:.2f} MB")
    except:
        pass
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 测试连接
        cursor.execute("SELECT COUNT(*) FROM articles")
        article_count = cursor.fetchone()[0]
        print(f"✓ 数据库连接成功，当前文章数: {article_count}")
        
        # 检查现有列
        cursor.execute("PRAGMA table_info(articles)")
        existing_columns = {row[1] for row in cursor.fetchall()}
        print(f"✓ 现有列数: {len(existing_columns)}")
        
        # 要添加的新列
        new_columns = [
            ("content_fetched", "INTEGER DEFAULT 0"),
            ("analyzed", "INTEGER DEFAULT 0"),
            ("school_name", "TEXT"),
            ("content_theme", "TEXT"),
            ("target_audience", "TEXT"),
            ("content_format_suggestion", "TEXT"),
            ("keywords", "TEXT"),
            ("summary", "TEXT"),
            ("potential_value", "TEXT"),
            ("theme_importance_score", "INTEGER"),
            ("insight_depth_score", "INTEGER"),
            ("uniqueness_score", "INTEGER"),
            ("final_score", "INTEGER"),
            ("score_rationale", "TEXT"),
            ("analysis_date", "TEXT"),
        ]
        
        # 添加缺失的列
        added_count = 0
        for column_name, column_type in new_columns:
            if column_name not in existing_columns:
                try:
                    sql = f"ALTER TABLE articles ADD COLUMN {column_name} {column_type}"
                    cursor.execute(sql)
                    print(f"✓ 添加列: {column_name}")
                    added_count += 1
                except Exception as e:
                    print(f"❌ 添加列失败 {column_name}: {e}")
            else:
                print(f"⊙ 列已存在，跳过: {column_name}")
        
        conn.commit()
        conn.close()
        
        if added_count > 0:
            print(f"\n✅ 迁移完成！成功添加 {added_count} 个新列")
        else:
            print(f"\n✓ 无需迁移 - 所有列已存在")
        
        return True
        
    except Exception as e:
        print(f"❌ 迁移失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("SQLite 数据库迁移工具")
    print("=" * 60)
    print()
    
    success = migrate_sqlite_directly()
    
    print()
    if success:
        print("✅ 数据库迁移成功完成！")
        print()
        print("下一步：")
        print("  1. 重启服务: python main.py")
        print("  2. 访问仪表盘: http://localhost:8001/static/dashboard.html")
    else:
        print("❌ 数据库迁移失败！")
    print("=" * 60)
