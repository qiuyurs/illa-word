import pandas as pd
import openai
import json
import time
import os
from typing import Dict, List, Any
from concurrent.futures import ThreadPoolExecutor, as_completed
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 从环境变量读取配置
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', 'your-api-key-here')
OPENAI_API_BASE = os.getenv('OPENAI_API_BASE', 'https://oneapi.lyzhan.cn/v1')
DATASET_FILE = os.getenv('DATASET_FILE', '数据集.xlsx')
API_DELAY = int(os.getenv('API_DELAY', '0'))
BATCH_SAVE = int(os.getenv('BATCH_SAVE', '10'))
MODEL_NAME = os.getenv('MODEL_NAME', 'GLM-4.5-Flash')
MAX_TOKENS = int(os.getenv('MAX_TOKENS', '5000'))
TEMPERATURE = float(os.getenv('TEMPERATURE', '0.8'))
PARALLEL_WORKERS = int(os.getenv('PARALLEL_WORKERS', '4'))

# 配置OpenAI客户端
client = openai.OpenAI(
    api_key=OPENAI_API_KEY,
    base_url=OPENAI_API_BASE
)

class DatasetProcessor:
    def __init__(self, api_key: str = None):
        """初始化数据集处理器"""
        self.api_key = api_key or OPENAI_API_KEY
        self.client = openai.OpenAI(
            api_key=self.api_key,
            base_url=OPENAI_API_BASE
        )
        
        self.system_prompt = """角色：你是一位专业的英语词汇整理大师，擅长从文本中精准提取不同英语等级所需学习的词汇。\n# 目标\n1. 从用户提供的段落中获取用户要学习的词语。\n2. 根据英语等级（A1：入门、A2：初级、B1：中级、B2：中高级、C1：高级、C2：精通），整理出每个等级需要学习的词语。\n3. 返回中文词语，不需要返回译文。\n# 技能\n1. 具备扎实的英语词汇知识，熟悉不同英语等级的词汇特点。\n2. 能够准确识别文本中的不同类型词汇。\n# 工作流程\n1. 仔细阅读用户提供的段落。\n2. 识别段落中所有的英语词语。\n3. 根据英语等级的划分标准，将词语归类到相应的等级。\n4. 按照输出格式要求，整理并输出每个等级对应的中文词语列表。\n# 约束\n1. 必须返回中文词语，不需要返回译文。\n2. 宁缺毋滥，如果该段话中没有对应等级要学习的词语，请返回空。\n3. A类请返回简单常用单词，B类返回重点难点单词，C类返回精通单词或短语。禁止返回任何多余内容。示例输出：{\"A1\":[\"书\",\"喜欢\"],\"A2\":[\"阅读\",\"有趣的\"],\"B1\":[\"学习\"],\"B2\":[\"高级的\",\"语法\"],\"C1\":[],\"C2\":[]}"""

    def read_dataset(self, file_path: str) -> pd.DataFrame:
        """读取数据集文件"""
        try:
            df = pd.read_excel(file_path)
            print(f"成功读取数据集，共 {len(df)} 行")
            return df
        except Exception as e:
            print(f"读取数据集失败: {e}")
            return pd.DataFrame()

    def get_words_from_openai(self, text: str) -> Dict[str, List[str]]:
        """调用OpenAI API获取词语"""
        if not text or pd.isna(text):
            return {"A1": [], "A2": [], "B1": [], "B2": [], "C1": [], "C2": []}
        
        try:
            response = self.client.chat.completions.create(
                model=MODEL_NAME,
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": text}
                ],
                temperature=TEMPERATURE,
                max_tokens=MAX_TOKENS
            )
            
            content = response.choices[0].message.content.strip()
            
            # 清理可能的markdown格式
            if content.startswith("```json"):
                content = content[7:]
            if content.endswith("```"):
                content = content[:-3]
            
            # 解析JSON
            result = json.loads(content.strip())
            
            # 确保所有等级都存在
            default_result = {"A1": [], "A2": [], "B1": [], "B2": [], "C1": [], "C2": []}
            default_result.update(result)

            print(f"OpenAI API返回结果: {default_result}")
            
            return default_result
            
        except Exception as e:
            print(f"调用OpenAI API失败: {e}")
            return {"A1": [], "A2": [], "B1": [], "B2": [], "C1": [], "C2": []}

    def process_row(self, row: pd.Series, row_index: int) -> Dict[str, List[str]]:
        """处理单行数据"""
        text_content = str(row.get('text', '')).strip()
        if not text_content:
            print(f"跳过第 {row_index + 2} 行：text列为空")
            return None
        
        print(f"处理第 {row_index + 2} 行：{text_content[:50]}...")
        
        # 调用OpenAI API
        words_result = self.get_words_from_openai(text_content)
        
        # 打印结果摘要
        total_words = sum(len(words) for words in words_result.values())
        print(f"  获取到 {total_words} 个词语")
        
        return words_result

    def process_single_row(self, row_data: tuple) -> tuple:
        """处理单个数据行（线程安全方法）"""
        index, row, file_path, df_copy = row_data
        
        try:
            # 跳过text列为空的行
            text_content = str(row.get('text', '')).strip()
            if not text_content:
                print(f"跳过第 {index + 2} 行：text列为空")
                return index, None, None
            
            # 如果B列不为空，跳过该行
            if pd.notna(row.get('B', None)) and str(row['B']).strip() != '':
                print(f"跳过第 {index + 2} 行：B列已有内容")
                return index, None, None
            
            print(f"处理第 {index + 2} 行（线程ID: {os.getpid()}）...")
            
            # 调用OpenAI API
            words_result = self.get_words_from_openai(text_content)
            
            if words_result is None:
                return index, None, None
            
            # 计算结果摘要
            total_words = sum(len(words) for words in words_result.values())
            print(f"  第 {index + 2} 行获取到 {total_words} 个词语")
            
            return index, words_result, True
            
        except Exception as e:
            print(f"处理第 {index + 2} 行时发生错误: {e}")
            return index, None, None

    def update_dataset_parallel(self, df: pd.DataFrame, file_path: str) -> None:
        """并行更新数据集文件"""
        # 确保列存在
        columns = ['A1', 'A2', 'B1', 'B2', 'C1', 'C2']
        for col in columns:
            if col not in df.columns:
                df[col] = ''
        
        # 筛选需要处理的行
        rows_to_process = []
        for index, row in df.iterrows():
            text_content = str(row.get('text', '')).strip()
            if not text_content:
                print(f"跳过第 {index + 2} 行：text列为空")
                continue
            
            if pd.notna(row.get('B', None)) and str(row['B']).strip() != '':
                print(f"跳过第 {index + 2} 行：B列已有内容")
                continue
            
            rows_to_process.append((index, row))
        
        total_rows = len(rows_to_process)
        if total_rows == 0:
            print("没有需要处理的行")
            return
        
        print(f"共 {total_rows} 行需要处理，使用 {PARALLEL_WORKERS} 个并行线程")
        
        # 创建线程参数，包含完整的行数据
        process_args = [(index, df.loc[index], file_path, df.copy()) for index, _ in rows_to_process]
        
        processed_count = 0
        processed_indices = set()
        
        # 使用线程池并行处理
        with ThreadPoolExecutor(max_workers=PARALLEL_WORKERS) as executor:
            future_to_index = {executor.submit(self.process_single_row, args): args[0] for args in process_args}
            
            for future in as_completed(future_to_index):
                try:
                    index, words_result, success = future.result()
                    
                    if success:
                        # 将词语写入对应列
                        for level, words in words_result.items():
                            if words:  # 只写入非空列表
                                df.at[index, level] = '，'.join(words)
                        
                        # 在B列记录模型名称
                        df.at[index, 'B'] = MODEL_NAME
                        processed_count += 1
                        processed_indices.add(index)
                        
                        # 每次处理完后立即保存文件，避免数据丢失
                        df.to_excel(file_path, index=False)
                        print(f"第 {index + 2} 行处理完成并保存！已处理 {processed_count}/{total_rows} 行")
                
                except Exception as e:
                    print(f"并行处理出现错误: {e}")
                
                finally:
                    # 添加延迟避免API限制
                    if API_DELAY > 0:
                        time.sleep(API_DELAY)
        
        print(f"数据集更新完成！共处理了 {processed_count} 行数据")

    def run(self, file_path: str = DATASET_FILE):
        """运行完整流程"""
        print("开始处理数据集...")
        
        # 检查API密钥
        if not OPENAI_API_KEY or OPENAI_API_KEY == "your-api-key-here":
            print("错误：请设置OpenAI API密钥")
            print("方法1：在config.py中设置 OPENAI_API_KEY")
            print("方法2：设置环境变量 OPENAI_API_KEY")
            return
        
        # 读取数据集
        df = self.read_dataset(file_path)
        if df.empty:
            return

        # 显示并行配置
        print(f"并行线程数: {PARALLEL_WORKERS}")
        print(f"批处理大小: {BATCH_SAVE}")

        # 如果A列存在，重命名为text
        if 'A' in df.columns:
            print("检测到A列，重命名为text")
            df.rename(columns={'A': 'text'}, inplace=True)

        # 检查text列是否存在
        if 'text' not in df.columns:
            print("文件中缺少'text'列")
            return
        
        # 处理数据集（并行版本）
        self.update_dataset_parallel(df, file_path)
        
        print("处理完成！")

def main():
    """主函数"""
    processor = DatasetProcessor()
    processor.run()

if __name__ == "__main__":
    main()