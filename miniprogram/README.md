# 深圳中考志愿参谋 · 微信小程序版

由 H5 单文件版（`../app.html`）迁移而来，功能对齐 **8 张卡片**。

## 一、怎么跑起来

1. 下载并安装 [微信开发者工具](https://developers.weixin.qq.com/miniprogram/dev/devtools/download.html)（稳定版即可）。
2. 打开开发者工具 → **导入项目** → 选择本目录的**上一级**（也就是包含 `project.config.json` 的那个文件夹）。
   - 目录结构要求：
     ```
     HighSchoolExam/
       project.config.json      ← 导入时选这一层
       miniprogram/             ← 小程序源码
     ```
3. AppID 填你自己的；没有就点「测试号」。
4. 点「编译」，模拟器里就能用了。

## 二、目录说明

```
miniprogram/
  app.js / app.json / app.wxss     全局配置与设计变量（颜色、卡片、药丸等）
  sitemap.json
  pages/index/
    index.js      页面控制器：输入 → 模型 → setData
    index.wxml    8 张卡片的模板
    index.wxss    页面级补充样式
  utils/
    model.js      推荐引擎（从 H5 原样迁移，内含数据与全部算法）
    view.js       把模型状态解析成 WXML 可直接渲染的数组
```

### model.js 是什么

它是 H5 版那段 13 万字符脚本的**原样搬运**，只在外面套了一层「极简虚拟 DOM」：

```js
const _STORE = {};
function _el(id) { ... }        // 用对象模拟 document.getElementById
const document = _DOC;          // 模块内局部声明，不污染全局
```

所以 H5 里那 100 个业务函数**一行没改**就能跑，包括推荐算法、体检规则、档位详解、画像。

`render()` 会把每张卡片渲染成 HTML 写进虚拟 DOM，`view.js` 再用正则把 HTML 解析回结构化数组。这样做的好处是**文字与 H5 逐字一致**，不会出现「两版说法不一样」。

## 三、页面怎么驱动模型

```js
const M = require('../../utils/model.js');
const V = require('../../utils/view.js');

// 首次
M.initDefaults();                 // 注入与 H5 首屏一致的控件默认值
M.setInput('est', '580');
M.setEst('580');                  // 与 H5 的 oninput 等价
M.recommendStable();              // 收敛求解（H5 实际会跑两遍，这里显式循环）
const v = V.buildView(M);         // → setData
```

**两类刷新要区分**（H5 也是这么分的）：

| 操作 | 调用 | 效果 |
|---|---|---|
| 改分数 / 排名 / 人数 / AC-D 类别 | `refresh()` → `recommendStable()` | **重新组卷** |
| 换学校 / 勾走读 / 调顺序 / 开关项 | `refreshOnly()` → `render()` | 只重渲染，**不动方案** |

搞反了就会出现「手动调好又被冲掉」的 bug，已修。

## 四、已验证

| 项目 | 结果 |
|---|---|
| 模型与 H5 一致性 | **36/36 完全一致**（18 个分数 × AC/D，比对 12 志愿 + 走读勾选 + 指标生） |
| 页面交互 | onLoad / 改分 / 切类别 / 勾走读 / 调序 / 换校 / 搜索 / 保存恢复 / 情景 / 画像 全通过 |
| WXML 静态检查 | 标签配对 ✓、19 个事件处理器齐全 ✓、顶层变量全部来自 data ✓ |
| 包体积 | 209 KB（主包上限 2 MB） |

## 五、和 H5 版的已知差异

| 项 | H5 | 小程序 |
|---|---|---|
| 定稿存储 | `localStorage` | `wx.setStorageSync` |
| 学校画像 | 独立弹层 + 同档横向对比表 | `wx.showModal` 纯文本（对比表暂未做） |
| 池外学校 | 行内表单 | 暂未接入（`insertCustom` 已导出，可直接复用） |
| 字体 | 系统字体栈 | 跟随微信 |

## 六、发布前要补的

1. `project.config.json` 里的 `appid` 换成正式 AppID。
2. 小程序后台补充：服务类目选「教育 > 教育信息服务」。
3. 首屏加一句免责声明（页脚已有，建议再放到「关于」页）。
4. 若要上线正式版，建议把 `miniprogram/utils/model.js` 里的校名、分数线做一次数据核对（见根目录 `lines_2022_2026.json`）。
