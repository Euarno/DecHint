# DecHint

**Hex-Rays 伪代码表达式简化提示插件** — 非侵入式注释增强工具

[English](README.md)

> 版本 1.1.0 · IDA Pro 9.x + Hex-Rays · IDAPython 3.x

---

## 功能概述

DecHint 遍历 Hex-Rays 反编译器的 **ctree（表达式 AST）**，将每一个子表达式与 35 条代数简化规则进行匹配，并将识别结果以 **伪代码注释** 和 **交互式报告对话框** 两种方式呈现——全程不修改反编译结果本身。

- ❌ **不修改** IDA 数据库或反编译输出
- ✅ 所有建议以可移除的 `[DH]` 前缀注释形式展示
- ✅ 保守策略：宁可漏报，不可误报

---

## 安装

将 `dechint/` 文件夹整体复制到 IDA 的 plugins 目录下：

```
<IDA安装目录>/plugins/dechint/
```

IDA 9.x 会自动扫描子目录中的 `ida-plugin.json` 并加载插件，无需手动注册。

### 目录结构

```
dechint/
├── ida-plugin.json              # IDA 9.x 插件描述
├── dechint_entry.py             # 入口点 (PLUGIN_ENTRY)
├── __init__.py
├── LICENSE                      # MIT 许可证
├── README.md                    # 英文文档
├── README_CN.md                 # 本文件（中文）
├── dh_core/
│   ├── plugin.py                # plugin_t + 动作注册 + UI hooks
│   ├── analyzer.py              # 4 层分析流水线（Match → Normalize → Conflict Resolution → Render）
│   ├── rules.py                 # 规则引擎 — 35 条简化规则
│   ├── expr_utils.py            # 表达式工具（类型检查、结构匹配、pretty-print、副作用分析）
│   ├── models.py                # 数据模型（RewriteHint、置信度等级）
│   ├── settings.py              # 运行时设置
│   └── comment_writer.py        # 通过 treeloc_t 将 hints 写为伪代码注释
└── dh_ui/
    ├── report_window.py          # PyQt5 报告对话框（带复选框）
    └── settings_dialog.py        # PyQt5 设置对话框
```

---

## 使用方法

### 快速开始

1. 在 IDA 中打开一个二进制文件，按 **F5** 反编译函数。
2. 按 **Ctrl+Shift+H**（或 *Edit → Plugins → DecHint*）启动分析。
3. 弹出交互式报告表格，展示所有检测到的简化建议。
4. 勾选想要写入的 hint，点击 **"Write Selected"** 将其插入为伪代码注释。

### 右键菜单

在伪代码窗口中右键，`DecHint/` 子菜单包含：

| 操作 | 说明 |
|------|------|
| **Analyze Current Function** | 分析当前函数并打开报告（Ctrl+Shift+H） |
| **Settings…** | 打开设置对话框 |

### 报告对话框功能

- **逐行复选框** — 选择哪些 hint 写入注释
- **按置信度过滤** — 切换 Safe / Conditional 显示
- **文本搜索** — 按规则名、表达式文本等过滤
- **Write Selected / Write All / Clear Comments** 按钮
- **双击** 任意行可跳转到 IDA 中对应地址
- **Copy** 复制结果到剪贴板
- **Refresh** 重新分析无需关闭窗口

### 设置选项

| 选项 | 默认值 | 说明 |
|------|--------|------|
| Show safe rules | ✅ | 显示安全（始终有效）规则的结果 |
| Show conditional rules | ✅ | 显示有条件规则的结果 |
| Show candidate rules | ❌ | 显示低置信度候选项 |
| Max hints per line | 2 | 单行伪代码最多写入的提示数 |

---

## 分析流水线

分析器采用 **4 层流水线**：

| 层 | 职责 |
|----|------|
| **1. Match** | 全量扫描 — 每条规则对每个表达式节点运行，不提前 break |
| **2. Normalize** | 精确去重（相同地址 + 规则 + 重写文本） |
| **3. Conflict Resolution** | 按地址分组冲突消解：大 span 优先 → safe 优于 conditional → 高优先级优先 → 跨地址子串吞并 |
| **4. Render** | 双输出：*report*（近全量列表，给对话框）和 *comment*（严格冲突消解子集，给注释） |

---

## 规则一览（共 35 条）

### Safe 规则 — 始终有效

| 规则 | 模式 | 简化为 |
|------|------|--------|
| `div-mul-mod-identity` | `a*(x/a) + x%a` | `x` |
| `sub-div-mul-to-mod` | `x - (x/a)*a` | `x % a` |
| `base-plus-div-mul-mod` | `base + a*(x/a) + x%a` | `base + x` |
| `nested-mod-identity` | `((x%a)/b)*b + (x%a)%b` | `x % a` |
| `redundant-cast` | `(T)(T)x` | `(T)x` |
| `linear-index-normalize` | `N*((x%M)/N) + (x%M)%N` | `x % M` |
| `array-index-simplify` | `arr[复杂索引]` | `arr[简化索引]` |
| `add-zero` | `x + 0` | `x` |
| `mul-one` | `x * 1` | `x` |
| `xor-self` | `x ^ x` | `0` |
| `sub-self` | `x - x` | `0` |
| `double-neg` | `-(-x)` | `x` |
| `double-bnot` | `~(~x)` | `x` |
| `or-self` | `x \| x` | `x` |
| `and-self` | `x & x` | `x` |
| `shift-by-zero` | `x << 0` / `x >> 0` | `x` |
| `and-all-ones` | `x & 0xFFFFFFFF` | `x` |
| `xor-zero` | `x ^ 0` | `x` |
| `or-zero` | `x \| 0` | `x` |
| `xor-all-ones` | `x ^ 0xFF…F` | `~x` |

### Conditional 规则 — 需要满足条件

| 规则 | 模式 | 简化为 | 条件 |
|------|------|--------|------|
| `mul-zero` | `x * 0` | `0` | 无副作用 |
| `and-zero` | `x & 0` | `0` | 无副作用 |
| `or-all-ones` | `x \| 0xFF…F` | `0xFF…F` | 无副作用 |
| `mul-pow2-to-shift` | `x * 2^k` | `x << k` | 整数等价 |
| `div-pow2-to-shift` | `x / 2^k` | `x >> k` | 无符号或非负 |
| `mod-pow2-to-and` | `x % 2^k` | `x & (2^k-1)` | 无符号或非负 |
| `and-to-mod-pow2` | `x & (2^k-1)` | `x % 2^k` | 可读性建议 |
| `twos-complement-add-normalize` | `x + 0x61C88647` | `x - 0x9E3779B9` | uint32 补码 |
| `twos-complement-sub-normalize` | `x - 0xFFFFFFFF` | `x + 1` | uint32 补码 |
| `shift-mask-explain` | `(x >> k) << k` | `x & ~mask` | 移位-掩码等价 |
| `sub-shift-mask-to-mod` | `x - ((x>>k)<<k)` | `x % 2^k` | 无符号或非负 |
| `mul-neg-one` | `x * 0xFF…F` | `-x` | 二进制补码 |
| `add-neg-const` | `x + 0xFFFFFFFC` | `x - 4` | 二进制补码 |
| `add-self` | `x + x` | `x << 1` | 等价变换 |
| `shl-one-to-pow2` | `1 << k` | `2^k` | 可读性提示 |

---

## 注释格式

写入伪代码的注释以 `[DH]` 为前缀，便于识别和批量清除：

```
// [DH] dword_51A0[((8 * ((v3 % 64) / 8)) + ((v3 % 64) % 8))]
// [DH]   =>  dword_51A0[v3 % 64]
// [DH]   [safe] rule: array-index-simplify
```

```
// [DH] (x + 0x61C88647)
// [DH]   =>  (x - 0x9E3779B9)
// [DH]   assume: uint32 two's complement
// [DH]   [conditional] rule: twos-complement-add-normalize
```

**Clear Comments** 按钮仅删除 `[DH]` 前缀的行，不影响用户手动输入的注释。

---

## 技术说明

### 注释定位 (treeloc_t)

Hex-Rays 伪代码注释通过 `cfunc_t.set_user_cmt(treeloc_t, text)` 写入。

- **普通语句行**（以 `;` 结尾）：使用 `get_line_item() → ptail.loc` 定位。
- **控制结构头行**（`if` / `while` / `for` / `switch`）：使用 parent-aware `CV_PARENTS` 访问器构建 `expr_ea → 控制 cinsn_t` 映射，然后用 `treeloc_t { insn.ea, ITP_BLOCK1 }` 定位——与 IDA 用户按 `/` 添加注释使用的坐标相同。

### 表达式相等性

`exprs_equal()` 进行结构比较，支持**交换律感知**——对 `+`、`*`、`&`、`|`、`^` 等运算符也检查交换后的操作数顺序。

### 副作用分析

`is_side_effect_free()` 递归检查表达式是否包含函数调用、赋值或前/后缀自增/减操作。`mul-zero`、`and-zero` 等规则利用此函数决定置信度为 SAFE 还是 CONDITIONAL。

---

## 已知限制

1. 仅支持单函数、单表达式级别分析——无跨函数分析
2. 类型推断依赖 Hex-Rays——类型缺失时部分 conditional 规则可能不触发
3. 设置仅限当前 IDA 会话（不持久化）

---

## 许可证

[MIT License](LICENSE) — Copyright © 2026 Euarno
