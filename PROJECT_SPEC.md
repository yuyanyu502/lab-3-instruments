# 道路工程三台仪器 · 微信扫码实训系统执行需求文档（给 Dot / Muse）

## 1. 项目总览
本压缩包包含 **3 台道路工程实验室核心仪器** 的手机竖屏微信扫码专版（与之前 `LRK-WH802L` 相同架构：本地 MP3 真人语音 + 1:1 真机面板交互仿真 + 5关实操考核凭证 + 可打印 A4 图文手册与自动计算实验记录表），并附带一个统一导航首页 `index.html`：

| 子目录 | 仪器型号与名称 | 执行标准 | 配音条数 |
| :--- | :--- | :--- | :---: |
| `syd-2801f/` | **SYD-2801F 针入度试验器**（上海昌吉） | JTG E20—2011 (T 0604) | 10 条 |
| `bm-x5/` | **BM-X5 智能数字化摆式摩擦系数测定仪** | JTG 3450—2019 (T 0964) | 10 条 |
| `syd-2806f/` | **SYD-2806F 沥青软化点试验器**（上海昌吉） | JTG E20—2011 (T 0606) | 8 条 |

**统一部署优势**：只需部署 **1 个静态站点**（如 `https://your-site.com/`），三台仪器分别通过 `/syd-2801f/`、`/bm-x5/`、`/syd-2806f/` 独立访问，并由脚本一键生成 **3 张独立的高清仪器扫码贴纸**。

---

## 2. 目录结构
```text
lab-3-instruments/
├── index.html                        # 实验室三仪器总导航页
├── PROJECT_SPEC.md                   # 本文档（执行规范与验收清单）
├── README.md                         # 简要说明
├── syd-2801f/
│   ├── index.html                    # SYD-2801F 针入度试验器四合一主程序
│   └── audio/                        # [待生成] s01.mp3 ~ s10.mp3
├── bm-x5/
│   ├── index.html                    # BM-X5 摆式摩擦系数测定仪四合一主程序
│   └── audio/                        # [待生成] s01.mp3 ~ s10.mp3
├── syd-2806f/
│   ├── index.html                    # SYD-2806F 沥青软化点试验器四合一主程序
│   └── audio/                        # [待生成] s01.mp3 ~ s08.mp3
└── scripts/
    ├── all_audio_scripts.json        # 三台仪器共 28 条旁白文本与动作数据源
    ├── generate_all_audio.py         # 一键生成全部 28 个中文 MP3 配音
    └── make_all_qr_posters.py        # 一键生成 3 张 300 DPI 打印版贴纸 PNG
```

---

## 3. 自动化执行步骤（请按顺序执行）

### 第 1 步：安装 Python 依赖（Windows）
```bash
pip install edge-tts "qrcode[pil]" pillow
```

### 第 2 步：一键生成全部 28 条中文教学 MP3 配音
```bash
python scripts/generate_all_audio.py
```
- 默认使用沉稳清晰男声 `zh-CN-YunxiNeural`、语速 `-12%`；如需女声可加参数 `--voice zh-CN-XiaoxiaoNeural --force`。
- **验收标准**：
  - `syd-2801f/audio/` 下存在 `s01.mp3`～`s10.mp3`
  - `bm-x5/audio/` 下存在 `s01.mp3`～`s10.mp3`
  - `syd-2806f/audio/` 下存在 `s01.mp3`～`s08.mp3`
  - 全部 28 个文件均大于 10 KB。

### 第 3 步：本地 HTTP 服务启动与逐台验收
```bash
python -m http.server 8000
```
浏览器打开 `http://localhost:8000`（建议 F12 切换手机竖屏 `390×844`），依次进入三台仪器核验：
1. **SYD-2801F 针入度试验器** (`/syd-2801f/`)：
   - 教学视频有声且音画同步，无黄色降级提示；
   - 真机仿真可调平水准泡、开电源与照明、对针清零、5 秒贯入动画、擦净标准针并完成 3 点极差判定。
2. **BM-X5 摆式摩擦系数测定仪** (`/bm-x5/`)：
   - 教学视频演示空摆校零、126mm 校核、逐键输入温度 `25℃`、未洒水告警及 5 次摆测；
   - 真机仿真按面板真实按键可完成温度设置、5 次摆测与 `查询` 输出 `BPN20`。
3. **SYD-2806F 沥青软化点试验器** (`/syd-2806f/`)：
   - 教学视频演示水浴选择、开启磁力搅拌、保温 15 分、5.0℃/min 升温及双球下坠 25.4mm 触底动画；
   - 真机仿真未开搅拌或高软化点试样未切甘油浴时会正确告警，双球落底后自动修约至 `0.5℃`。

### 第 4 步：推送至 GitHub 并部署公网 HTTPS 网址
```bash
git init
git add .
git commit -m "feat: add 3 lab instrument tutorials with local MP3 audio"
```
- **推荐部署**：在 **腾讯云 EdgeOne Pages** 或 **阿里云 ESA Pages** 绑定该 GitHub 仓库（静态根目录直接部署，无需构建命令），国内微信扫码秒开、MP3 播放不卡顿。
- **备用部署**：GitHub Public 仓库开启 GitHub Pages（`main` 分支 `/(root)`）。

### 第 5 步：微信无代理实测并一键生成 3 张仪器箱贴纸
1. 手机关闭代理后微信打开部署好的主网址，逐个进入 3 台仪器测试播放声音。
2. 确认无误后运行贴纸生成脚本（替换为实际公网主网址）：
   ```bash
   python scripts/make_all_qr_posters.py "https://你的实际部署网址"
   ```
3. 在 `qr_posters/` 目录下将生成 3 张 300 DPI 高清 PNG 贴纸，打印塑封后分别贴在对应仪器旁或仪器箱盖内侧即可。
