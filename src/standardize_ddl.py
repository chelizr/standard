import re

def remove_comments(sql_content):
    """
    移除SQL中的注释并不留空行
    """
    # 移除多行注释 /* ... */
    sql_content = re.sub(r'/\*.*?\*/', '', sql_content, flags=re.DOTALL)
    # 移除单行注释 -- 并移除空行
    sql_content = re.sub(r'--.*?$', '', sql_content, flags=re.MULTILINE)
    # 移除单行注释 # 并移除空行
    sql_content = re.sub(r'#.*?$', '', sql_content, flags=re.MULTILINE)
    # 移除多余的空行
    sql_content = re.sub(r'\n\s*\n', '\n', sql_content)
    return sql_content

def reformat_table_properties(sql_content):
    """
    重写TBLPROPERTIES，使其格式化成一行一个键值对
    """
    if 'TBLPROPERTIES' not in sql_content.upper():
        return sql_content
    
    start_index = sql_content.upper().find('TBLPROPERTIES')
    end_index = sql_content.find(')', start_index)
    
    if start_index == -1 or end_index == -1:
        return sql_content
    
    props_str = sql_content[start_index + len('TBLPROPERTIES'):end_index]
    
    # 移除多余空格，并以逗号分割
    props_list = [p.strip() for p in props_str.split(',') if p.strip()]
    
    # 构建新的格式化字符串
    new_props_str = 'TBLPROPERTIES (\n'
    for prop in props_list:
        new_props_str += f"  {prop},\n"
    new_props_str += ')'
    
    # 替换原始字符串
    return sql_content[:start_index] + new_props_str + sql_content[end_index+1:]

def reorder_columns(sql_content):
    """
    重排字段顺序，将COMMENT提到字段后面
    """
    pattern = re.compile(r"(\w+\s+(?:STRING|BIGINT|INT|DOUBLE|DECIMAL|TINYINT|SMALLINT|TIMESTAMP)(?:,\s*|\s*))(?:\s*COMMENT\s*'(.*?)')?", re.IGNORECASE | re.DOTALL)
    
    # 查找所有匹配项
    matches = list(pattern.finditer(sql_content))
    if not matches:
        return sql_content
        
    # 构建一个新的字段列表，将COMMENT移到末尾
    new_content = ""
    last_end = 0
    for match in matches:
        full_match = match.group(0)
        col_and_type = match.group(1).strip()
        comment = match.group(2)
        
        # 将匹配前的内容添加到新内容中
        new_content += sql_content[last_end:match.start()]
        
        if comment:
            new_content += f"{col_and_type} COMMENT '{comment}'"
        else:
            new_content += col_and_type
            
        last_end = match.end()
    
    # 将匹配后的剩余内容添加到新内容中
    new_content += sql_content[last_end:]
    
    return new_content
    
def align_columns(sql_content):
    """
    对齐字段、字段类型和注释
    """
    lines = sql_content.split('\n')
    aligned_lines = []
    in_create_table = False
    columns_block = []

    for line in lines:
        stripped_line = line.strip()

        if stripped_line == '':
            aligned_lines.append(line)
            continue
            
        if re.match(r'CREATE\s+TABLE', stripped_line, re.IGNORECASE):
            in_create_table = True
            aligned_lines.append(line)
            continue

        if in_create_table and stripped_line.startswith('('):
            aligned_lines.append(line)
            continue

        if in_create_table and stripped_line.startswith(')'):
            in_create_table = False
            # 在这里处理收集到的列
            if columns_block:
                max_col_len = max(len(re.split(r'\s+', col.strip())[0]) for col in columns_block if re.split(r'\s+', col.strip()))
                max_type_len = max(len(re.split(r'\s+', col.strip())[1]) for col in columns_block if re.split(r'\s+', col.strip()))

                for col_line in columns_block:
                    parts = re.split(r'\s+', col_line.strip(), maxsplit=1)
                    col_name = parts[0]
                    remainder = parts[1]
                    
                    # 重新构建对齐后的行
                    aligned_line = f"    {col_name.ljust(max_col_len)} {remainder.ljust(max_type_len + 5)}"
                    aligned_lines.append(aligned_line)
                
                columns_block = []

            aligned_lines.append(line)
            continue
            
        if in_create_table:
            columns_block.append(line)
            continue
        
        aligned_lines.append(line)

    return '\n'.join(aligned_lines)

def standardize_ddl_statement(ddl_content):
    """
    将非标准 DDL 语句转换为标准 DDL 语句。
    
    参数:
    ddl_content (str): 非标准的 DDL 脚本内容。
    
    返回:
    str: 标准化的 DDL 脚本内容。
    """
    # 1. 移除注释
    sql_content = remove_comments(ddl_content)
    
    # 2. 重排列的顺序，将 COMMENT 提到后面
    sql_content = reorder_columns(sql_content)
    
    # 3. 格式化 TBLPROPERTIES
    sql_content = reformat_table_properties(sql_content)
    
    # 4. 对齐字段
    sql_content = align_columns(sql_content)
    
    return sql_content