import requests
import sqlite3
from typing import Optional

PUBLISHER_DB_PATH = '.publisher_db.sqlite'

_session = requests.Session()
_session.headers.update({
    "User-Agent": "BibFormatter/1.0 (mailto:fuck@world.com)"
})


def _populate_initial_data():
    """
    填充初始的期刊-出版商映射数据
    """
    initial_mappings = [
        # IEEE Journals
        ('IEEE Internet of Things Journal', 'IEEE', 'initial'),
        ('IEEE Transactions on Circuits and Systems I: Regular Papers', 'IEEE', 'initial'),
        ('IEEE Transactions on Circuits and Systems II: Express Briefs', 'IEEE', 'initial'),
        ('IEEE Transactions on Neural Networks and Learning Systems', 'IEEE', 'initial'),
        ('IEEE Transactions on Industrial Electronics', 'IEEE', 'initial'),
        ('IEEE Transactions on Cybernetics', 'IEEE', 'initial'),
        ('IEEE Access', 'IEEE', 'initial'),
        ('Ieee Access', 'IEEE', 'initial'),  # 处理大小写变体
        
        # Springer Journals
        ('Cognitive Neurodynamics', 'Springer', 'initial'),
        ('SN Computer Science', 'Springer', 'initial'),
        ('Nonlinear Dynamics', 'Springer', 'initial'),
        ('Nature', 'Springer Nature', 'initial'),
        
        # Elsevier Journals
        ('Neural Networks', 'Elsevier', 'initial'),
        ('Pattern Recognition', 'Elsevier', 'initial'),
        ('Applied Mathematical Modelling', 'Elsevier', 'initial'),
        ('Expert Systems with Applications', 'Elsevier', 'initial'),
        
        # MDPI Journals
        ('Electronics', 'MDPI', 'initial'),
        ('Sensors', 'MDPI', 'initial'),
        ('Applied Sciences', 'MDPI', 'initial'),
        ('Mathematics', 'MDPI', 'initial'),
        
        # Others
        ('Science', 'AAAS', 'initial'),
        ('The Bell System Technical Journal', 'Nokia Bell Labs', 'initial'),
    ]
    
    try:
        with sqlite3.connect(PUBLISHER_DB_PATH) as conn:
            cursor = conn.cursor()
            cursor.execute('PRAGMA foreign_keys=ON')
            for journal, publisher, source in initial_mappings:
                cursor.execute('''
                    INSERT OR REPLACE INTO journal_publisher_mapping 
                    (journal_name, publisher_name, source, updated_at)
                    VALUES (?, ?, ?, CURRENT_TIMESTAMP)
                ''', (journal, publisher, source))
            cursor.close()
            conn.commit()
            
    except sqlite3.Error as e:
        print(f"SQLite error while populating initial data: {e}")

try:
    with sqlite3.connect(PUBLISHER_DB_PATH) as conn:
        cursor = conn.cursor()
        
        # 创建主映射表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS journal_publisher_mapping (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                journal_name TEXT NOT NULL UNIQUE,
                publisher_name TEXT NOT NULL,
                source TEXT DEFAULT 'manual',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # 创建索引
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_journal_name ON journal_publisher_mapping(journal_name)')
        
        conn.commit()
        
        # 检查是否需要填充初始数据
        cursor.execute('SELECT COUNT(*) FROM journal_publisher_mapping')
        count = cursor.fetchone()[0]
        
        if count == 0:
            print("📚 Initializing database with initial data...")
            _populate_initial_data()
except sqlite3.Error as e:
    print(f"SQLite error: {e}")
    exit(1)

def _find_publisher_crossref(journal_name: str) -> Optional[str]:
        """
        使用Crossref API查找期刊出版商
        """
        try:
            # Crossref期刊搜索API
            url = "https://api.crossref.org/journals"
            params = {"query": journal_name, "rows": 5}  # 只获取前5个结果

            response = _session.get(url, params=params, timeout=10)
            response.raise_for_status()

            data = response.json()

            if data["message"]["items"]:
                for journal in data["message"]["items"]:
                    # 检查期刊名称是否匹配
                    if journal_name.lower() in journal.get("title", "").lower():
                        return journal.get("publisher")

                # 如果没有精确匹配，返回第一个结果的出版商
                return data["message"]["items"][0].get("publisher")

            return None

        except Exception as e:
            print(f"Crossref API error: {e}")
            return None

def _find_publisher_doaj(journal_name: str) -> Optional[str]:
    """
    使用DOAJ API查找开放获取期刊的出版商信息
    """
    try:
        # DOAJ搜索API
        url = "https://doaj.org/api/search/journals"
        params = {"title": journal_name}

        response = _session.get(url, params=params, timeout=10)
        response.raise_for_status()

        data = response.json()

        if data["results"]:
            for journal in data["results"]:
                bibjson = journal.get("bibjson", {})
                publisher = bibjson.get("publisher", {}).get("name")
                if publisher:
                    return publisher

        return None

    except Exception as e:
        print(f"DOAJ API error: {e}")
        return None

def _find_publisher_db(journal_name: str) -> Optional[str]:
    """
    从SQLite数据库中查找期刊出版商
    """
    try:
        with sqlite3.connect(PUBLISHER_DB_PATH) as conn:
            cursor = conn.cursor()
            
            # 首先尝试精确匹配
            cursor.execute('''
                SELECT publisher_name FROM journal_publisher_mapping 
                WHERE journal_name = ? COLLATE NOCASE
            ''', (journal_name,))
            
            result = cursor.fetchone()
            if result:
                return result[0]
            
            # 然后尝试模糊匹配
            cursor.execute('''
                SELECT publisher_name FROM journal_publisher_mapping 
                WHERE journal_name LIKE ? COLLATE NOCASE
                ORDER BY confidence DESC
                LIMIT 1
            ''', (f'%{journal_name}%',))
            
            result = cursor.fetchone()
            if result:
                return result[0]
            
            return None
            
    except sqlite3.Error as e:
        print(f"⚠️  Database query failed: {e}")
        return None

def _keyword_match(journal_name: str) -> Optional[str]:
        """
        基于关键词的出版商匹配
        """
        journal_lower = journal_name.lower()
        keyword_map = {
            'ieee': 'IEEE',
            'springer': 'Springer',
            'elsevier': 'Elsevier',
            'nature': 'Springer Nature',
            'mdpi': 'MDPI',
            'acm': 'ACM',
            'wiley': 'Wiley',
            'taylor': 'Taylor & Francis',
            'sage': 'SAGE Publications'
        }
        
        for keyword, publisher in keyword_map.items():
            if keyword in journal_lower:
                return publisher
        
        return None

def _save_to_db(journal_name: str, publisher_name: str, source: str):
    """
    将找到的映射关系保存到数据库
    """
    try:
        with sqlite3.connect(PUBLISHER_DB_PATH) as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT OR REPLACE INTO journal_publisher_mapping 
                (journal_name, publisher_name, source, updated_at)
                VALUES (?, ?, ?, CURRENT_TIMESTAMP)
            ''', (journal_name, publisher_name, source))
            
            conn.commit()
            
    except sqlite3.Error as e:
        print(f"⚠️  Failed to save to database: {e}")

def find_publisher(journal_name: str) -> Optional[str]:
    """
    综合查找期刊出版商：优先数据库，然后API
    """
    if not journal_name:
        return None

    # 第一步：尝试从数据库查找
    publisher = _find_publisher_db(journal_name)
    if publisher:
        # print(f"📚 Found in database: {publisher}")
        return publisher
    
    # 第二步：尝试Crossref API
    publisher = _find_publisher_crossref(journal_name)
    if publisher:
        # print(f"🌐 Found via Crossref API: {publisher}")
        _save_to_db(journal_name, publisher, 'crossref_api')
        return publisher
    # 第三步：尝试DOAJ API
    publisher = _find_publisher_doaj(journal_name)
    if publisher:
        # print(f"🌐 Found via DOAJ API: {publisher}")
        _save_to_db(journal_name, publisher, 'doaj_api')
        return publisher
    # 第四步：关键词匹配
    publisher = _keyword_match(journal_name)
    if publisher:
        # print(f"🔍 Found via keyword match: {publisher}")
        _save_to_db(journal_name, publisher, 'keyword_match')
        return publisher