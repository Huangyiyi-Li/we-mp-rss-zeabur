"""
Database Migration Script
Adds new columns to the articles table for AI analysis support
"""
from core.db import DB
from core.print import print_info, print_success, print_error, print_warning
from sqlalchemy import text


def migrate_database():
    """Add new columns to articles table for AI analysis"""
    print_info("Starting database migration...")
    
    try:
        engine = DB.get_engine()
        
        # Check if we're using SQLite or MySQL
        db_url = str(engine.url)
        is_sqlite = db_url.startswith('sqlite')
        
        print_info(f"Database type: {'SQLite' if is_sqlite else 'MySQL'}")
        print_info(f"Database URL: {db_url.split('@')[-1] if '@' in db_url else db_url.split(':///')[-1]}")
        
        with engine.connect() as conn:
            # Test connection first
            try:
                conn.execute(text("SELECT 1"))
                print_success("Database connection successful")
            except Exception as e:
                print_error(f"Database connection test failed: {e}")
                print_warning("Please check your database configuration and ensure the database server is running")
                return False
            
            # List of new columns to add
            new_columns = [
                ("content_fetched", "BOOLEAN DEFAULT 0" if is_sqlite else "BOOLEAN DEFAULT FALSE"),
                ("analyzed", "BOOLEAN DEFAULT 0" if is_sqlite else "BOOLEAN DEFAULT FALSE"),
                ("school_name", "VARCHAR(500)"),
                ("content_theme", "VARCHAR(255)"),
                ("target_audience", "TEXT"),
                ("content_format_suggestion", "VARCHAR(255)"),
                ("keywords", "TEXT"),
                ("summary", "TEXT"),
                ("potential_value", "TEXT"),
                ("theme_importance_score", "INTEGER"),
                ("insight_depth_score", "INTEGER"),
                ("uniqueness_score", "INTEGER"),
                ("final_score", "INTEGER"),
                ("score_rationale", "TEXT"),
                ("analysis_date", "DATETIME" if is_sqlite else "DATETIME"),
            ]
            
            # Check existing columns
            try:
                if is_sqlite:
                    result = conn.execute(text("PRAGMA table_info(articles)"))
                    existing_columns = {row[1] for row in result.fetchall()}
                else:
                    result = conn.execute(text("SHOW COLUMNS FROM articles"))
                    existing_columns = {row[0] for row in result.fetchall()}
            except Exception as e:
                print_error(f"Failed to check existing columns: {e}")
                return False
            
            # Add missing columns
            added_count = 0
            for column_name, column_type in new_columns:
                if column_name not in existing_columns:
                    try:
                        sql = f"ALTER TABLE articles ADD COLUMN {column_name} {column_type}"
                        conn.execute(text(sql))
                        conn.commit()
                        print_success(f"Added column: {column_name}")
                        added_count += 1
                    except Exception as e:
                        print_error(f"Error adding column {column_name}: {e}")
                        # Continue with other columns
                else:
                    print_warning(f"Column {column_name} already exists, skipping")
            
            if added_count > 0:
                print_success(f"Migration complete! Added {added_count} new columns.")
            else:
                print_info("No migration needed - all columns already exist.")
        
    except Exception as e:
        print_error(f"Migration failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True


if __name__ == "__main__":
    success = migrate_database()
    if success:
        print_success("✓ Database migration completed successfully!")
    else:
        print_error("✗ Database migration failed!")
