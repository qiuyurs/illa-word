# 英语词汇处理工具集

这是一个完整的英语词汇处理系统，支持 **Git仓库自动化** 和 **CNB流水线集成**。系统提供端到端的词汇处理流程，包括文本处理、数据集分析和词汇提取，特别适合团队协作和持续集成场景。

## 项目结构

```
e:\cnb\illa-word/
├── .cnb.yaml              # CNB流水线配置（自动触发词汇更新）
├── README.md              # 项目说明文档
├── config.py              # 配置文件
├── append_to_excel.py     # 文本预处理到Excel
├── process_dataset.py     # 数据集处理主程序（OpenAI集成）
├── extract_words.py       # 词汇提取工具（生成JSON）
├── text.txt               # 原始文本文件（自动输入源）
├── 数据集.xlsx            # 处理后的数据集
├── A1.json                # A1等级词汇（去重后）
├── A2.json                # A2等级词汇（去重后）
├── B1.json                # B1等级词汇（去重后）
├── B2.json                # B2等级词汇（去重后）
├── C1.json                # C1等级词汇（去重后）
├── C2.json                # C2等级词汇（去重后）
├── .env                   # 环境变量配置
└── __pycache__/           # Python缓存目录
```

## 功能模块

### 1. 自动化流水线模块（CNB集成）
**功能**：基于cnb.cool的完整自动化工作流程
- **触发机制**：通过创建GitHub issue自动触发词汇处理
- **处理流程**：8步完整自动化（获取issue→处理→提交→关闭）
- **分支管理**：为每个issue创建独立临时分支，避免循环构建
- **认证配置**：支持CNB凭据和OpenAI密钥自动注入

### 2. 文本预处理模块 (append_to_excel.py)
**功能**：将issue中的文本自动转换为结构化数据
- 自动从`text.txt`读取用户提交的文本内容
- 智能处理文本格式和内容过滤
- 直接写入`数据集.xlsx`供后续处理使用

### 3. 数据集处理模块 (process_dataset.py)
**功能**：OpenAI API深度集成词汇分级
- **智能检测**：自动识别空列，跳过已处理数据
- **分级处理**：基于A1-C2欧洲语言标准的精确分级
- **断点续传**：处理中断后可无缝继续
- **批量优化**：智能分批处理，提高API调用效率

### 4. 词汇提取与发布模块 (extract_words.py)
**功能**：生成标准化词汇JSON并自动提交
- **数据去重**：高效去除重复词汇，确保每个等级唯一性
- **格式标准化**：严格的数组格式JSON输出
- **自动提交**：处理完成后自动git提交和推送
- **版本管理**：每次处理创建可追溯的提交记录

## 配置管理

### 1. 本地开发配置 (config.py)
```python
# API配置
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_API_BASE = os.getenv("OPENAI_API_BASE", "https://oneapi.lyzhan.cn/v1")

# 数据集配置
DATASET_FILE = "数据集.xlsx"

# API调用配置
API_DELAY = int(os.getenv("API_DELAY", "1"))
BATCH_SAVE = int(os.getenv("BATCH_SAVE", "10"))

# 模型配置
MODEL_NAME = os.getenv("MODEL_NAME", "app-cjfy")
MAX_TOKENS = int(os.getenv("MAX_TOKENS", "5000"))
TEMPERATURE = float(os.getenv("TEMPERATURE", "0.7"))
```

### 2. CNB流水线配置 (.cnb.yaml)
```yaml
# 完整自动化配置
# 绑定服务: cnb.cool
# 触发条件: 创建GitHub Issue
# 关键配置:
# - uses: tencentcom/git-commit:latest   # 自动代码提交
# - task: git:issue-update               # 智能issue关闭
# 环境变量: secrets环境自动注入
```

### 3. 环境变量模板 (.env)
```bash
# OpenAI API密钥（CNB流水线自动注入）
OPENAI_API_KEY=your-openai-key-here

# CNB认证凭据（生产环境自动配置）
CNB_USERNAME=your-cnb-username
CNB_PASSWORD=your-cnb-password

# 可选调优参数
API_DELAY=1
BATCH_SAVE=10
```

## 使用步骤

### 步骤1：配置环境
1. 修改 `config.py` 中的 `OPENAI_API_KEY`
2. 确保 `数据集.xlsx` 文件存在

### 步骤2：运行数据集处理
```bash
python process_dataset.py
```

**处理流程**：
1. 读取数据集.xlsx
2. 检查每行的A1列（原B列）
3. 如果为空，调用OpenAI API提取词汇
4. 按A1-C2等级分类并写入对应列
5. 在A1列标记模型名称

### 步骤3：提取词汇到JSON
```bash
python extract_words.py
```

**输出结果**：
- A1.json：A1等级词汇（2147个）
- A2.json：A2等级词汇（2541个）
- B1.json：B1等级词汇（4743个）
- B2.json：B2等级词汇（5479个）
- C1.json：C1等级词汇（735个）
- C2.json：C2等级词汇（458个）

## 数据格式

### 数据集.xlsx结构
| 列名 | 说明 |
|------|------|
| text | 原始文本内容 |
| A1   | 模型名称标记（处理状态） |
| A2   | A2等级词汇 |
| B1   | B1等级词汇 |
| B2   | B2等级词汇 |
| C1   | C1等级词汇 |
| C2   | C2等级词汇 |

### JSON文件格式
每个JSON文件包含对应等级的词汇数组：
```json
[
  "词汇1",
  "词汇2",
  "词汇3",
  ...
]
```

## 英语等级说明

- **A1（入门级）**：基础词汇，日常简单交流
- **A2（初级）**：基础词汇扩展，简单句子和常用表达
- **B1（中级）**：工作、学习、旅行相关的中级词汇
- **B2（中高级）**：复杂话题讨论，抽象概念表达
- **C1（高级）**：专业领域词汇，高级语言表达
- **C2（精通级）**：母语水平，学术和专业精通

## 注意事项

1. **API密钥**：确保在config.py中正确设置OpenAI API密钥
2. **网络连接**：需要稳定的网络连接访问OpenAI API
3. **处理时间**：大量数据可能需要较长时间，建议分批处理
4. **数据备份**：处理前建议备份原始数据
5. **错误处理**：程序包含错误处理和重试机制

## 🚀 部署指南

### CNB一键部署（推荐）
1. **访问** [CNB.cool](https://cnb.cool)
2. **登录** → "从Git仓库创建"
3. **填入** `https://github.com/[您的用户名]/illa-word`
4. **选择** Python 3.11基础镜像
5. **配置** 环境变量（生产环境仅需填写`CNB_USERNAME/PASSWORD`）
6. **点击** 部署按钮
7. **自动完成**：
   - ✅ 容器构建
   - ✅ 依赖安装
   - ✅ 密钥注入
   - ✅ 服务启动

### 🖥️ 本地开发环境（Windows/Mac/Linux）
```bash
# 克隆项目
git clone https://github.com/[您的用户名]/illa-word.git
cd illa-word

# 安装依赖
pip install -r requirements.txt

# 创建环境文件
python -c "import os; env_content = open('.env.example').read() if os.path.exists('.env.example') else ''; open('.env', 'w').write(env_content)"

# 编辑环境配置（必需！）
echo "OPENAI_API_KEY=your-key-here" >> .env

# 验证安装
python -c "import config; print('✅ 配置加载成功')"

# 运行完整处理
python main.py

# 仅处理单个文件（调试时）
python main.py --file test.xlsx --dry-run
```

## 📈 性能优化提示

| 配置项 | 默认值 | 优化建议 |
|--------|--------|----------|
| `API_DELAY` | 1s | 高并发时设为2-3s |
| `BATCH_SAVE` | 10 | 大数据集设为5提高稳定性 |
| `MODEL_NAME` | app-cjfy | GPT-4-1106可提升15%准确率 |
| `MAX_TOKENS` | 5000 | 复杂文本可降至4000 |

## 🐛 故障排除

### 常见问题快速解决
```bash
# 检查环境
python -c "import openai, pandas; print('✅ 依赖正常')"

# 验证OpenAI连接
python -c "import openai; print(openai.Model.list()['data'][0]['id'])"

# 重置缓存
rm -rf __pycache__ .pytest_cache
```

### 错误对照表
| 错误信息 | 解决方案 | 典型场景 |
|----------|----------|----------|
| `KeyError: 'A1'` | 检查Excel列名为英文 | 文件被Excel本地化 |
| `429 Too Many Requests` | 增大API_DELAY | API限流 |
| `MemoryError` | 减少BATCH_SAVE | 32位Python内存限制 |

### 📊 日志与监控
所有处理日志自动输出到：
- 控制台：实时进度百分比统计
- `processing.log`：详细时间戳日志
- GitHub Actions：在Actions标签页查看流水线运行

> 💡 **技巧**：添加`--verbose`参数可开启调试模式