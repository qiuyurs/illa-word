import pandas as pd
import random
import os

def read_and_append_to_excel():
    """读取text.txt内容，每3-5行分组追加写入数据集.xlsx，并检测字符长度"""
    
    # 检查文件是否存在
    text_file = "text.txt"
    excel_file = "数据集.xlsx"
    
    if not os.path.exists(text_file):
        print(f"错误: {text_file} 文件不存在")
        return
    
    # 读取text.txt内容，按行分割
    with open(text_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    if not lines:
        print(f"{text_file} 文件为空")
        return
    
    # 去掉每行的末尾换行符
    lines = [line.rstrip('\n\r') for line in lines]
    
    # 按3-5行进行分组并检测字符长度
    grouped_data = []
    current_group = []
    pending_content = ""
    
    for line in lines:
        current_group.append(line)
        
        # 当积累的行数足够时进行分组处理
        if len(current_group) >= 3:
            # 随机决定分组大小（3-5行）
            group_size = random.randint(3, min(5, len(current_group)))
            group_text = '\n'.join(current_group[:group_size])
            
            # 如果有之前的待处理内容，先合并
            if pending_content:
                group_text = pending_content + '\n' + group_text
                pending_content = ""
            
            # 检测字符长度
            if len(group_text) >= 30:
                grouped_data.append(group_text)
                current_group = current_group[group_size:]
            else:
                # 字符长度不足，累积到下一批
                pending_content = group_text
                current_group = current_group[group_size:]
    
    # 处理剩余的行
    if current_group:
        remaining_text = '\n'.join(current_group)
        
        # 合并待处理内容
        if pending_content:
            remaining_text = pending_content + '\n' + remaining_text
        
        # 如果总长度足够或这是唯一的数据，添加到最后一批
        if remaining_text and (len(remaining_text) >= 30 or not grouped_data):
            grouped_data.append(remaining_text)
        elif remaining_text:
            # 内容累积但不到30字符，检查是否可以合并到最后一组
            if grouped_data and len(grouped_data[-1] + remaining_text) >= 30:
                grouped_data[-1] += '\n' + remaining_text
            elif remaining_text:
                # 作为独立条目添加，即使小于30字符（避免数据丢失）
                grouped_data.append(remaining_text)
    
    # 创建DataFrame
    df_new = pd.DataFrame({'text': grouped_data})
    
    # 检查数据集.xlsx是否存在
    if os.path.exists(excel_file):
        # 读取现有文件
        df_existing = pd.read_excel(excel_file)
        # 追加数据
        df_combined = pd.concat([df_existing, df_new], ignore_index=True)
    else:
        # 创建新文件
        df_combined = df_new.copy()
    
    # 保存到Excel
    df_combined.to_excel(excel_file, index=False)
    print(f"成功处理完成，共写入 {len(grouped_data)} 个分组到 {excel_file}")

if __name__ == "__main__":
    read_and_append_to_excel()