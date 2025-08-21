#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
提取词汇到JSON文件
读取数据集.xlsx中的A1-C2列，提取词汇并去重保存到对应的JSON文件
"""

import pandas as pd
import json
import os
from typing import List, Set

# 数据集文件路径
DATASET_FILE = "数据集.xlsx"

class WordExtractor:
    """词汇提取器"""
    
    def __init__(self, dataset_file: str = DATASET_FILE):
        self.dataset_file = dataset_file
        self.columns = ['A1', 'A2', 'B1', 'B2', 'C1', 'C2']
    
    def read_dataset(self) -> pd.DataFrame:
        """读取数据集文件"""
        try:
            if not os.path.exists(self.dataset_file):
                print(f"错误：文件 {self.dataset_file} 不存在")
                return pd.DataFrame()
            
            df = pd.read_excel(self.dataset_file)
            print(f"成功读取数据集，共 {len(df)} 行")
            return df
        except Exception as e:
            print(f"读取数据集时出错：{e}")
            return pd.DataFrame()
    
    def extract_words_from_text(self, text: str) -> List[str]:
        """从文本中提取词汇列表"""
        if pd.isna(text) or not str(text).strip():
            return []
        
        # 将文本转换为字符串并分割
        text = str(text).strip()
        
        # 按逗号、空格、顿号等分隔符分割
        separators = [',', '，', '、', ' ', '\t', '\n', '\r']
        words = [text]
        
        for sep in separators:
            new_words = []
            for word in words:
                new_words.extend(word.split(sep))
            words = new_words
        
        # 清理词汇：去除空白字符，过滤空值
        words = [word.strip() for word in words if word.strip()]
        
        return words
    
    def get_unique_words(self, words_list: List[str]) -> List[str]:
        """获取去重后的词汇列表，去除单字符词汇"""
        seen: Set[str] = set()
        unique_words = []
        
        for word in words_list:
            word = word.strip()
            if word and len(word) > 1 and word not in seen:
                seen.add(word)
                unique_words.append(word)
        
        return unique_words
    
    def save_words_to_json(self, words: List[str], filename: str):
        """将词汇保存到JSON文件"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(words, f, ensure_ascii=False, indent=2)
            print(f"已保存 {len(words)} 个词汇到 {filename}")
        except Exception as e:
            print(f"保存文件 {filename} 时出错：{e}")
    
    def process_column(self, df: pd.DataFrame, column: str) -> List[str]:
        """处理单个列，提取并去重词汇"""
        if column not in df.columns:
            print(f"警告：列 {column} 不存在")
            return []
        
        # 获取该列的所有文本
        column_data = df[column].dropna().astype(str)
        
        # 提取所有词汇
        all_words = []
        for text in column_data:
            words = self.extract_words_from_text(text)
            all_words.extend(words)
        
        # 去重
        unique_words = self.get_unique_words(all_words)
        
        print(f"列 {column}：共提取 {len(all_words)} 个词汇，去重后 {len(unique_words)} 个")
        return unique_words
    
    def run(self):
        """运行词汇提取"""
        print("开始提取词汇...")
        
        # 读取数据集
        df = self.read_dataset()
        if df.empty:
            return
        
        # 检查列名
        print("数据集列名：", list(df.columns))
        
        # 处理每个列
        for column in self.columns:
            if column in df.columns:
                words = self.process_column(df, column)
                if words:
                    filename = f"{column}.json"
                    self.save_words_to_json(words, filename)
            else:
                print(f"跳过不存在的列：{column}")
        
        print("词汇提取完成！")

def main():
    """主函数"""
    extractor = WordExtractor()
    extractor.run()

if __name__ == "__main__":
    main()