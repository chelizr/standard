import re

def capitalize_sql_keywords(sql_content):
    """
    将 Hive SQL 脚本中的指定关键字转换为大写。
    """
    keywords = [
        'CREATE', 'TABLE', 'IF', 'NOT', 'EXISTS', 'COMMENT',
        'PARTITIONED', 'BY', 'STORED', 'AS', 'TBLPROPERTIES',
        'EXTERNAL', 'STRING', 'BIGINT', 'INT', 'DOUBLE', 'DECIMAL',
        'ORC', 'DROP', 'SELECT', 'FROM', 'WHERE', 'AND', 'OR', 'LIKE',
        'GROUP', 'ORDER', 'BY', 'LIMIT', 'JOIN', 'LEFT', 'RIGHT', 'INNER',
        'FULL', 'OUTER', 'ON', 'UNION', 'ALL', 'DISTINCT', 'COUNT',
        'SUM', 'AVG', 'MAX', 'MIN', 'CASE', 'WHEN', 'THEN', 'ELSE', 'END',
        'NULL', 'VIEW', 'EXPLAIN', 'EXTENDED', 'USING', 'TEXTFILE',
        'ROW', 'FORMAT', 'DELIMITED', 'FIELDS', 'TERMINATED', 'WITH',
        'SERDEPROPERTIES', 'OPTIONS', 'INPUTFORMAT', 'OUTPUTFORMAT',
        'CAST'
    ]
    
    # 构建一个正则表达式模式，以匹配所有关键字
    pattern = r'\b(' + '|'.join(keywords) + r')\b'
    
    # 使用 re.sub() 进行不区分大小写的替换
    # lambda 函数用于将匹配到的关键字转换为大写
    return re.sub(pattern, lambda m: m.group(0).upper(), sql_content, flags=re.IGNORECASE)