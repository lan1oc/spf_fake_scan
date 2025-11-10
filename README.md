# 🎯 SPF邮件伪造测试工具

一个用于测试域名SPF（Sender Policy Framework）配置的安全工具，可以帮助检测邮件系统的安全漏洞。

## ⚠️ 免责声明

**本工具仅供安全研究和授权测试使用。请勿用于非法用途。使用本工具进行未经授权的测试可能违反法律法规。使用者需自行承担使用本工具的一切后果。**

## 📋 功能特性

- ✅ **单个域名测试** - 快速测试单个域名的SPF配置
- ✅ **批量域名测试** - 从文件批量导入测试多个域名
- ✅ **SPF记录检查** - 自动检测并分析SPF记录配置
- ✅ **策略强度分析** - 评估SPF策略的安全级别
- ✅ **智能域名提取** - 支持从URL、邮箱等多种格式自动提取域名
- ✅ **二级域名识别** - 正确识别 `.com.cn`、`.co.uk` 等二级域名后缀
- ✅ **交互式操作** - 友好的命令行交互界面
- ✅ **命令行模式** - 支持脚本自动化调用
- ✅ **域名去重** - 自动去除重复域名

## 📦 安装

### 1. 系统要求

- Python 3.6+
- Windows / Linux / macOS

### 2. 安装依赖

```bash
pip install dnspython
```

### 3. 下载工具

```bash
git clone https://github.com/lan1oc/spf_fake_scan.git
cd spf_fake_scan
```

### 4. 配置目标文件

```bash
# 复制示例文件
cp targets.txt.example targets.txt

# 编辑 targets.txt，添加你要测试的域名
# 注意：targets.txt 已被 .gitignore 忽略，不会被上传到仓库
```

## 🚀 使用方法

### 交互式模式（推荐）

直接运行脚本，跟随提示操作：

```bash
python spf_fake.py
```

#### 单个域名测试

1. 选择模式 `1` (单个域名测试)
2. 输入收件人邮箱（一般只有163邮箱能成功）
3. 输入要测试的域名或URL（支持多种格式）：
   - 纯域名：`example.com`
   - 带www：`www.example.com`
   - URL格式：`http://www.example.com`
   - HTTPS：`https://example.com/path`
   - 邮箱格式：`admin@example.com`
4. 输入邮件内容（可选，默认为"wow"）
5. 选择是否检查SPF记录
6. 确认发送测试邮件

#### 批量域名测试

1. 选择模式 `2` (批量域名测试)
2. 输入收件人邮箱
3. 选择域名来源：
   - 选项 `1`：从文件读取（默认 `targets.txt`）
   - 选项 `2`：手动输入域名列表
4. 输入邮件内容（可选）
5. 选择测试类型：
   - 选项 `1`：仅检查SPF记录（推荐）
   - 选项 `2`：检查SPF + 发送测试邮件
6. 确认开始测试

### 命令行模式

#### 单个域名测试

```bash
# 基本测试
python spf_fake.py --to target@example.com --from fake@domain.com --body "测试内容"

# 带SPF检查
python spf_fake.py --to target@example.com --from fake@domain.com --check-spf

# 自定义主题
python spf_fake.py -t target@example.com -f fake@domain.com --subject "测试主题" --body "测试内容"
```

#### 批量测试

```bash
# 仅检查SPF记录（推荐）
python spf_fake.py --to target@example.com --batch targets.txt --check-only

# 检查SPF并发送测试邮件
python spf_fake.py --to target@example.com --batch targets.txt --body "批量测试"

# 静默模式
python spf_fake.py -t target@example.com -b targets.txt --check-only --quiet
```

## 📁 域名文件格式

### 配置说明

1. 使用提供的 `targets.txt.example` 作为模板
2. 复制为 `targets.txt`：`cp targets.txt.example targets.txt`
3. 在 `targets.txt` 中添加你的目标域名
4. **注意**：`targets.txt` 已被 `.gitignore` 忽略，不会上传到 Git 仓库

### 文件格式

每行一个域名或URL。工具支持以下格式：

```text
# 这是注释行，会被忽略

# 纯域名
example.com
test.org

# URL格式（自动提取根域名）
http://www.company.com
https://www.example.com/
http://shop.example.com:8080

# 带二级后缀的域名
http://www.company.com.cn
https://example.co.uk

# 邮箱格式（自动提取域名）
admin@example.com

# IP地址（会自动跳过）
http://192.168.1.1
```

## 📊 SPF策略说明

工具会自动分析SPF记录并显示策略强度：

| SPF策略 | 含义 | 安全级别 |
|---------|------|----------|
| `-all` | 严格策略，拒绝未授权邮件 | 🔒 高 |
| `~all` | 软拒绝策略，标记为垃圾邮件 | ⚠️ 中 |
| `+all` | 允许所有，无保护 | ❌ 低 |
| `?all` | 中性策略，不做判断 | ⚠️ 低 |
| 无记录 | 完全无保护 | ❌ 极低 |

## 💡 使用示例

### 示例1：检查单个域名

```bash
$ python spf_fake.py
============================================================
🎯 SPF邮件伪造测试工具 - 交互式模式
============================================================

📋 请选择测试模式:
   1. 单个域名测试
   2. 批量域名测试

请选择模式 (1/2): 1

📧 请输入您的邮箱地址 (收件人): test@163.com

🌐 请输入要测试的域名或URL: http://www.example.com.cn
✅ 已提取域名: example.com.cn

...
```

### 示例2：批量检查SPF记录

```bash
$ python spf_fake.py --to admin@test.com --batch targets.txt --check-only

✅ 成功加载 10 个域名

🚀 开始批量SPF测试...
📊 总计域名: 10
📧 收件人: admin@test.com
============================================================

[1/10] 🌐 测试域名: example.com
----------------------------------------
📋 SPF记录: v=spf1 include:spf.163.com -all
🛡️  策略: 严格策略 (拒绝未授权邮件)
✅ 域名受SPF保护

...
```

## 🔍 支持的域名格式

### 自动识别的格式

- ✅ `example.com` → `example.com`
- ✅ `www.example.com` → `example.com`
- ✅ `http://www.example.com` → `example.com`
- ✅ `https://www.example.com/path` → `example.com`
- ✅ `http://example.com:8080` → `example.com`
- ✅ `admin@example.com` → `example.com`

### 二级域名后缀支持

- ✅ `www.company.com.cn` → `company.com.cn`
- ✅ `http://www.example.co.uk` → `example.co.uk`
- ✅ `https://www.test.net.au` → `test.net.au`

支持的二级后缀包括：
- 中国：`.com.cn`、`.net.cn`、`.org.cn`、`.edu.cn`、`.gov.cn` 等
- 英国：`.co.uk`、`.org.uk`、`.ac.uk` 等
- 日本：`.co.jp`、`.or.jp`、`.ne.jp` 等
- 澳大利亚：`.com.au`、`.net.au`、`.org.au` 等
- 其他国家/地区的常见二级后缀

## 📝 命令行参数

| 参数 | 简写 | 说明 |
|------|------|------|
| `--to` | `-t` | 收件人邮箱地址 |
| `--from` | `-f` | 伪造的发件人邮箱地址 |
| `--subject` | - | 邮件主题 |
| `--body` | - | 邮件内容 |
| `--batch` | `-b` | 批量测试模式，指定域名文件路径 |
| `--check-only` | - | 仅检查SPF记录，不发送邮件 |
| `--check-spf` | - | 检查伪造域名的SPF记录 |
| `--quiet` | `-q` | 静默模式，减少输出 |
| `--header` | - | 自定义邮件头（格式：`Header:Value`） |

## 🛡️ 安全建议

### 对于域名管理员

1. **配置SPF记录**：为您的域名添加正确的SPF记录
2. **使用严格策略**：建议使用 `-all` 而不是 `~all`
3. **定期检查**：定期使用本工具检查SPF配置是否正确
4. **配合DKIM和DMARC**：SPF、DKIM、DMARC三者配合使用效果最佳

### SPF记录示例

```text
# 使用腾讯企业邮箱
v=spf1 include:spf.mail.qq.com -all

# 使用网易邮箱
v=spf1 include:spf.163.com -all

# 使用阿里云邮箱
v=spf1 include:spf.mxhichina.com -all

# 自定义IP
v=spf1 ip4:192.168.1.0/24 -all

# 组合使用
v=spf1 include:spf.163.com ip4:192.168.1.1 -all
```

## ❓ 常见问题

### Q1: 为什么有些域名测试失败？

**A:** 可能原因包括：
- 域名不存在或无法解析
- 收件服务器拒绝连接
- 网络问题或防火墙限制
- 格式不正确（IP地址无法作为域名）

### Q2: 测试显示"受SPF保护"但邮件仍被接收？

**A:** 可能原因：
- 收件服务器未严格执行SPF检查
- SPF策略为软拒绝（`~all`）而非硬拒绝（`-all`）
- 邮件被标记为垃圾邮件但未完全拒绝

### Q3: 批量测试时速度很慢？

**A:** 工具在批量测试时会添加随机延迟（1-3秒），避免被邮件服务器限制。这是正常现象。

### Q4: 提示"跳过无效域名"？

**A:** 检查输入格式：
- IP地址不会被识别为域名
- 确保URL格式正确
- 域名至少包含一个点（`.`）

## 🔧 开发与部署

### 上传到 GitHub

如果你想将代码推送到自己的 GitHub 仓库：

```bash
# 初始化 Git 仓库（如果还没有）
git init

# 添加远程仓库
git remote add origin https://github.com/lan1oc/spf_fake_scan.git

# 添加文件（targets.txt 会被自动忽略）
git add .

# 提交
git commit -m "Initial commit"

# 推送到 GitHub
git push -u origin main
```

**重要提示**：
- ✅ `targets.txt` 已被 `.gitignore` 忽略，不会被上传
- ✅ `targets.txt.example` 会被上传，作为示例
- ⚠️ 确保不要在代码中硬编码任何敏感信息

### 依赖库

- `dnspython` - DNS查询
- `smtplib` - SMTP邮件发送（内置）
- `urllib.parse` - URL解析（内置）

### 项目结构

```
spf_fake_scan/
├── spf_fake.py           # 主程序
├── targets.txt.example   # 域名列表示例文件
├── targets.txt           # 域名列表文件（被 .gitignore 忽略）
├── .gitignore            # Git 忽略规则
└── README.md             # 说明文档
```

## 📄 许可证

本项目仅供学习和安全研究使用。

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📧 联系方式

如有问题或建议，请通过 Issue 联系。

---

**再次提醒：本工具仅供授权测试使用，请遵守相关法律法规！**

