# Boundless Black 2 Guide — 产品规格书

> 域名建议：`boundlessblack2.guide`（12/02 查仍可注册）
> 竞品：`boundlessblack2.com`（已占精确匹配域名，仅 21 个 URL、13 个英文内容页，数据全塞一张表，11-20 后未更新）
> 参考模板：`pokemondb.net`（单页模板）、竞品站首页/导航（整体框架）

---

## 一、产品定位

**Boundless Black 2 攻略站**——宝可梦魔改版的数据型攻略站，核心价值是"玩家问什么，我就直接给一页"。

解决的真实搜索需求：
- `<宝可梦名> 在哪抓 boundless black 2`
- `<宝可梦名> 怎么进化`
- `<区域名> 有什么宝可梦`
- `boundless black 2 最新版本更新了什么`

### 核心数字

| 维度 | 竞品 boundlessblack2.com | 本站目标 |
|------|------------------------|---------|
| URL 总数 | 21 | 1,200+ |
| 宝可梦详情页 | 0（一张表塞 1,082 只） | 1,025 个独立页 |
| 区域页 | 3 | 156 个独立页（pre-game 60 + post-game 30 + johto 66） |
| 版本更新页 | 0（停在 11-20） | 每个版本 1 页 |
| 数据版本 | v1.0.8（文档标注） | 跟游戏版本同步更新 |

---

## 二、信息架构

### 顶部导航（照抄竞品结构，内容补全）

```
[Home]  [Pokédex]  [Routes]  [Mega Evolution]  [Evolutions]  [Legendaries]  [Regional Forms]  [Patch Notes]
```

### 完整 URL 树

```
/                                               ← 首页（枢纽页）
  /pokedex/                                     ← 宝可梦列表页（A-Z + 编号 + 类型筛选）
    /pokedex/<slug>/                            ← 单只宝可梦详情页（1,025 页）
  /routes/                                      ← 区域总览页（三分类 tab）
    /routes/unova-pre-game/                     ← Unova 通关前区域列表
    /routes/unova-post-game/                    ← Unova 通关后区域列表
    /routes/johto/                              ← Johto 区域列表
    /routes/<region-slug>/                      ← 单区域详情页（156 页）
  /mega-evolution/                              ← Mega 进化列表（照抄竞品）
    /mega-evolution/<slug>/                     ← 单只 Mega 详情
  /evolutions/                                  ← 进化链总览（照抄竞品）
  /legendaries/                                 ← 传说宝可梦列表（照抄竞品）
  /regional-forms/                              ← 地区形态列表（照抄竞品）
  /patch/                                       ← 版本更新列表
    /patch/<version-slug>/                      ← 单版本更新日志（如 /patch/1-0-9/）
  /features/                                    ← 游戏特色介绍页（照抄竞品）
  /release-date/                                ← 下载页（照抄竞品，只做下载指引，不放 ROM）
```

### Slug 规则

| 资源 | Slug 示例 | 规则 |
|------|----------|------|
| 宝可梦 | `bulbasaur`、`pikachu`、`darmanitan-zen` | 官方英文名小写，空格/特殊字符换连字符；地区形态加后缀如 `darmanitan-galar` |
| 区域 | `route-19`、`aspertia-city`、`virbank-complex-outer` | 小写 + 连字符，子区域用连字符替代冒号 |
| 版本 | `1-0-9`、`1-1-0` | 版本号点转连字符 |

### 首页模块

照抄竞品首页的模块结构，但替换/扩展内容：

```
┌─────────────────────────────────────────────┐
│  Hero: "Boundless Black 2 — Complete Guide"  │
│  副标题: All 1025 Pokémon • 156 Routes • v1.0.8 │
├─────────────────────────────────────────────┤
│  Quick Links                                 │
│  [Pokédex] [Routes] [Mega Evolution] [Legendaries] │
├─────────────────────────────────────────────┤
│  Latest Patch Notes                          │
│  ▸ v1.0.9 — 15 Pokémon added, 3 routes rebalanced │
│  ▸ v1.0.8 — Johto region complete            │
├─────────────────────────────────────────────┤
│  Featured Pokémon (随机或热门 Top 12)         │
│  [bulbasaur] [pikachu] [charizard] ...       │
├─────────────────────────────────────────────┤
│  Popular Routes                              │
│  [Route 19] [Lostlorn Forest] [Olivine City] │
├─────────────────────────────────────────────┤
│  Starter选择指南                             │
│  Bulbasaur / Charmander / Squirtle           │
└─────────────────────────────────────────────┘
```

---

## 三、数据模型

数据源：开发者文档 `magickappy.github.io/boundless-black-2/docs/index.html`（7.6MB 单页应用），内含所有宝可梦数据和遭遇表。

### 3.1 Pokémon（宝可梦）

| 字段 | 类型 | 说明 | 示例 |
|------|------|------|------|
| id | int | 全国图鉴编号 | 1 |
| local_id | int | Boundless Black 2 本地编号 | 1 |
| name | string | 英文名 | Bulbasaur |
| slug | string | URL slug | bulbasaur |
| types | string[2] | 属性（最多两个） | ["Grass", "Poison"] |
| species | string | 分类名 | Seed Pokémon |
| height | float | 米 | 0.7 |
| weight | float | kg | 6.9 |
| abilities | Ability[] | 特性（含 hidden） | [{name:"Overgrow", hidden:false}, {name:"Chlorophyll", hidden:true}] |
| gender_ratio | string | 性别比例 | "87.5% male, 12.5% female" |
| catch_rate | int | 捕获率 | 45 |
| base_friendship | int | 基础亲密度 | 50 |
| base_exp | int | 基础经验 | 64 |
| growth_rate | string | 成长曲线 | Medium Slow |
| egg_groups | string[] | 蛋组 | ["Grass", "Monster"] |
| egg_cycles | int | 孵蛋周期 | 20 |
| ev_yield | string | EV 加成 | "1 Sp. Atk" |
| stats | Stats | 种族值 | {hp:45, atk:49, def:49, spa:65, spd:65, spe:45, total:318} |
| evolution | Evolution | 进化链 | 见下方 |
| dex_entries | DexEntry[] | 图鉴描述（各版本） | 见下方 |
| moves | Moves | 技能表 | 见下方 |
| locations | Location[] | 在哪抓 | 见下方 |
| artwork | string | 官方立绘 URL | |
| sprites | Sprite[] | 各版本 sprite | |
| lang_names | LangName[] | 各语言名 | [{lang:"ja", name:"フシギダネ"}, ...] |
| updated_at | date | 数据最后更新版本 | v1.0.8 |

### 3.2 Evolution（进化链）

```typescript
{
  stage: number,           // 1 = 基础形态, 2 = 一阶进化, 3 = 二阶进化
  from: string,            // 前阶 slug（基础形态为 null）
  to: string,              // 后阶 slug（最终形态为 null）
  method: string,          // Level Up / Trade / Stone / Friendship / ...
  condition: string,        // "Lv 16" / "Reaper Cloth" / "High Friendship at Night"
  variants?: EvolutionVariant[]  // 分支进化（如 Wurmple → Silcoon/Cascoon）
}
```

### 3.3 Location（在哪抓）

```typescript
{
  region_slug: string,          // "route-19"
  region_name: string,          // "Route 19"
  encounter_method: string,     // "Grass" / "Dark grass" / "Surfing" / "Fishing" / "Rustling grass"
  rate: number,                 // 遭遇率百分比 20
  level_min: number,            // 最低等级 2
  level_max: number,            // 最高等级 3
  game_stage: string,           // "pre-game" / "post-game" / "johto"
  version: string               // 数据版本 "v1.0.8"
}
```

### 3.4 Region（区域）

| 字段 | 类型 | 说明 |
|------|------|------|
| slug | string | URL slug |
| name | string | 显示名 |
| game_stage | string | pre-game / post-game / johto |
| parent | string | 父区域 slug（子区域如 "Virbank Complex: outer" 的 parent 为 "virbank-complex"） |
| is_subregion | bool | 是否为子区域 |
| encounter_methods | string[] | 该区域可用的遭遇方式 ["Grass", "Dark grass", "Surfing", "Fishing"] |
| pokemon | Location[] | 该区域所有遭遇（反向关联 Location） |
| level_range | string | 该区域最低/最高等级跨度 "Lv 2–55" |
| updated_at | string | 数据版本 |

### 3.5 Patch（版本更新）

| 字段 | 类型 | 说明 |
|------|------|------|
| version | string | "1.0.9" |
| slug | string | "1-0-9" |
| released_at | date | 发布日期 |
| title | string | 更新标题 |
| changes | ChangeGroup[] | 变更分组 |
| breaking | bool | 是否需要重开档 |
| migration_note | string | 旧存档迁移说明（breaking=true 时必填） |

```typescript
ChangeGroup = {
  title: string,              // "Pokémon Added" / "Balance Changes" / "Bug Fixes"
  items: ChangeItem[]
}
ChangeItem = {
  type: "add" | "modify" | "remove",
  target: string,             // 宝可梦名 / 区域名 / 特性名
  detail: string              // 具体改动："Added Pikachu to Route 19 grass encounters"
}
```

---

## 四、核心页面模板

### 4.1 宝可梦详情页 `/pokedex/<slug>/`

**Title 公式**：`<Name> Pokédex: stats, moves, evolution & locations | Boundless Black 2 Guide`  
**Meta Description**：`Learn how to catch <Name> in Boundless Black 2 — stats, evolution chain, moves, locations and more. Updated for v1.0.8.`

**页面模块顺序**（照抄 pokemondb bulbasaur 页）：

```
┌─────────────────────────────────────────────────┐
│  Breadcrumb: Home > Pokédex > Bulbasaur         │
├─────────────────────────────────────────────────┤
│  [Prev #0000]  #0001 Bulbasaur  [Next #0002]   │
│                                                  │
│  ┌──────┐                                        │
│  │ Art  │   Grass · Poison                       │
│  │      │   Seed Pokémon                          │
│  └──────┘   0.7m / 6.9kg                          │
│              Abilities: Overgrow, Chlorophyll (H) │
│              Catch rate: 45                       │
├─────────────────────────────────────────────────┤
│  Contents: Info · Stats · Evolution · Dex ·      │
│            Moves · Locations · Languages         │
├─────────────────────────────────────────────────┤
│  ▼ Pokédex Data                                  │
│  ┌────────────────────┬──────────────────┐       │
│  │ National №         │ **0001**          │       │
│  │ Type               │ Grass · Poison     │       │
│  │ Species            │ Seed Pokémon      │       │
│  │ Height / Weight    │ 0.7m / 6.9kg      │       │
│  │ Abilities          │ Overgrow,         │       │
│  │                    │ Chlorophyll (H)    │       │
│  │ Gender             │ 87.5% ♂ / 12.5% ♀│       │
│  │ Catch Rate         │ 45                │       │
│  │ Base Friendship    │ 50                │       │
│  │ Base Exp           │ 64                │       │
│  │ Growth Rate        │ Medium Slow       │       │
│  │ Egg Groups         │ Grass, Monster    │       │
│  │ Egg Cycles         │ 20                │       │
│  │ EV Yield           │ 1 Sp. Atk         │       │
│  └────────────────────┴──────────────────┘       │
├─────────────────────────────────────────────────┤
│  ▼ Base Stats                                     │
│  ┌────────┬─────┬─────┬─────┐                     │
│  │ Stat   │ Base│ Min │ Max │                     │
│  ├────────┼─────┼─────┼─────┤                     │
│  │ HP     │ 45  │ 200 │ 294 │                     │
│  │ Attack │ 49  │ 92  │ 216 │                     │
│  │ ...    │     │     │     │                     │
│  │ Total  │ 318 │     │     │                     │
│  └────────┴─────┴─────┴─────┘                     │
├─────────────────────────────────────────────────┤
│  ▼ Type Defenses (属性相克)                        │
│  [Nor][Fir][Wat][Ele][Gra][Ice][Fig][Poi][Gro]    │
│  [Fly][Psy][Bug][Roc][Gho][Dra][Dar][Ste][Fai]    │
│  每个格子显示倍率，用颜色区分：2×红 / ½×绿 / 0×灰    │
├─────────────────────────────────────────────────┤
│  ▼ Evolution Chart                                │
│  #0001 Bulbasaur ──Lv 16──▶ #0002 Ivysaur         │
│  #0002 Ivysaur   ──Lv 32──▶ #0003 Venusaur        │
│  每只形态有 sprite 缩略图 + 可点击链接               │
├─────────────────────────────────────────────────┤
│  ▼ Pokédex Entries (Boundless Black 2)            │
│  直接用游戏内文本（开发者文档有）                      │
├─────────────────────────────────────────────────┤
│  ▼ Moves Learned                                  │
│  [Level Up] [TM] [Tutor] [Egg] 四个 tab           │
│  ┌────┬─────────┬──────┬────┬─────┬────┐          │
│  │ Lv │ Move    │ Type │Cat.│ Pwr │Acc │          │
│  ├────┼─────────┼──────┼────┼─────┼────┤          │
│  │ 1  │ Tackle  │Normal│    │ 40  │100 │          │
│  │ 3  │Vine Whip│ Grass │    │ 45  │100 │          │
│  └────┴─────────┴──────┴────┴─────┴────┘          │
├─────────────────────────────────────────────────┤
│  ▼ Locations — Where to catch Bulbasaur           │
│  在 Boundless Black 2 中可在以下地点遇到：           │
│  ┌──────────┬─────────┬──────┬───────┬────────┐    │
│  │ Region   │ Method  │ Rate │ Level │ Stage  │    │
│  ├──────────┼─────────┼──────┼───────┼────────┤    │
│  │Route 19  │ Grass   │ 5%   │ Lv 2–3│Pre-game│    │
│  │Pledge Grove│ Surfing│ 2%   │ Lv 5–8│Pre-game│    │
│  │Lostlorn Forest│Dark grass│ 5% │Lv 10–12│Pre-game││
│  └──────────┴─────────┴──────┴───────┴────────┘    │
│  每行 region 可点击跳转到区域详情页                     │
├─────────────────────────────────────────────────┤
│  ▼ Sprites                                        │
│  Showdown / Home / Gen 5 各版本 sprite 缩略图        │
├─────────────────────────────────────────────────┤
│  ▼ Languages                                      │
│  🇯🇵 フシギダネ   🇰🇷 이상해씨   🇨🇳 妙蛙种子  ...  │
├─────────────────────────────────────────────────┤
│  ▼ Related Pokémon                                │
│  同类型 / 同进化链 / 同区域常见                       │
└─────────────────────────────────────────────────┘
```

**关键说明**：
- Location 表是本站独有的——竞品站把遭遇数据堆在 3 张总表，本站把反向关联拉到每只宝可梦的详情页
- 所有表内跳转都走本站内部链接（区域 slug、进化链 slug）
- 数据版本标注在页脚：`Data source: Developer Documentation v1.0.8, last updated 2026-12-02`

### 4.2 区域详情页 `/routes/<region-slug>/`

**Title 公式**：`<Region Name> — Where to catch Pokémon | Boundless Black 2 Guide`  
**Meta Description**：`All wild Pokémon encounters at <Region Name> in Boundless Black 2 — encounter rates, levels and methods. Updated for v1.0.8.`

**页面模块顺序**：

```
┌─────────────────────────────────────────────────┐
│  Breadcrumb: Home > Routes > Unova Pre-game >    │
│              Route 19                            │
├─────────────────────────────────────────────────┤
│  Route 19                                        │
│  Unova • Pre-game • Lv 2–55                      │
│  [⬅ Route 18]  [📍 Map placeholder]  [➡ Route 20] │
├─────────────────────────────────────────────────┤
│  Overview                                        │
│  简要文字描述（照抄原版 Black 2 或写一段原创概要）     │
├─────────────────────────────────────────────────┤
│  ▼ Encounters (遭遇表)                           │
│  Tab 切换: [Grass] [Dark grass] [Surfing] [Fishing]│
│  ┌────────────┬──────┬────────┬──────┐           │
│  │ Pokémon    │ Rate │ Level  │ Note │           │
│  ├────────────┼──────┼────────┼──────┤           │
│  │ Patrat     │ 20%  │ Lv 2–3 │      │           │
│  │ Fletchling │ 20%  │ Lv 2–3 │      │           │
│  │ Skwovet    │ 10%  │ Lv 2–4 │      │           │
│  │ ...        │      │        │      │           │
│  └────────────┴──────┴────────┴──────┘           │
│  Rustling grass / dust clouds / shadows = 同 grass│
├─────────────────────────────────────────────────┤
│  ▼ Key Items & Events                            │
│  开发者文档里的 Key Items 数据渲染                  │
├─────────────────────────────────────────────────┤
│  ▼ Trainers                                      │
│  该区域可对战的训练家列表（开发者文档有）              │
├─────────────────────────────────────────────────┤
│  ▼ Connecting Routes                             │
│  相邻区域快速跳转                                   │
└─────────────────────────────────────────────────┘
```

### 4.3 版本更新页 `/patch/<version-slug>/`

**Title 公式**：`Boundless Black 2 v1.0.9 Patch Notes — What's New & Should You Restart?`  
**Meta Description**：`Full changelog for Boundless Black 2 v1.0.9. All Pokémon additions, balance changes, bug fixes and whether you need to start a new save.`

**页面模块顺序**：

```
┌─────────────────────────────────────────────────┐
│  Breadcrumb: Home > Patch Notes > v1.0.9         │
├─────────────────────────────────────────────────┤
│  v1.0.9 Patch Notes                              │
│  Released: 2026-12-15                             │
│  [⚠ Breaking Change — Save Migration Guide ➜]    │
├─────────────────────────────────────────────────┤
│  TL;DR                                           │
│  3 句话概括：改了什么、影响多大、要不要重开档         │
├─────────────────────────────────────────────────┤
│  ▼ Pokémon Added (+15)                           │
│  Bulbasaur • Ivysaur • Venusaur • ...            │
│  （每只可点击跳转详情页）                            │
├─────────────────────────────────────────────────┤
│  ▼ Encounter Changes                             │
│  Route 19: Patrat rate 20% → 15%                 │
│  Lostlorn Forest: New Zoroark spawn (5%)         │
├─────────────────────────────────────────────────┤
│  ▼ Balance Changes                               │
│  Pikachu: Attack 55 → 60, added Fairy move pool   │
├─────────────────────────────────────────────────┤
│  ▼ Bug Fixes                                     │
│  Fixed Relic Castle depth not loading            │
├─────────────────────────────────────────────────┤
│  ▼ Should You Restart?                           │
│  是/否/看情况 — 具体理由和存档影响分析              │
├─────────────────────────────────────────────────┤
│  Previous Versions                               │
│  [v1.0.8] [v1.0.7] ...                           │
└─────────────────────────────────────────────────┘
```

---

## 五、列表页模板

### 5.1 Pokédex 列表 `/pokedex/`

```
搜索框: 🔍 Search Pokémon...
筛选器: [All Types ▾] [Dual-Type Only ☐] [Starters Only ☐] [Legendary Only ☐] [Mega Only ☐]
排序: [By National № ▾] [By Boundless Local № ▾] [Alphabetical ▾]

卡片网格（responsive grid，每卡 160px 宽）:
  ┌──────┐  ┌──────┐  ┌──────┐
  │  Art │  │  Art │  │  Art │
  │ #001 │  │ #002 │  │ #003 │
  │Bulba │  │Ivy   │  │Venu  │
  │🌿☠️   │  │🌿☠️   │  │🌿☠️   │
  └──────┘  └──────┘  └──────┘
```

### 5.2 Routes 列表 `/routes/`

```
Tab: [Unova Pre-game] [Unova Post-game] [Johto]
每个 tab 下:
  ┌─────────────────────────────────────┐
  │ Unova Pre-game (60 areas, Lv 1–65)   │
  ├─────────────────────────────────────┤
  │ Cities (8)                           │
  │ [Aspertia City] [Virbank City] ...   │
  │                                     │
  │ Routes (15)                          │
  │ [Route 19] [Route 20] [Route 4] ...  │
  │                                     │
  │ Caves & Forests (12)                 │
  │ [Pledge Grove] [Lostlorn Forest] ...  │
  └─────────────────────────────────────┘
```

---

## 六、SEO 策略

### 6.1 技术 SEO

| 项目 | 实现方式 |
|------|---------|
| Site URL | `https://boundlessblack2.guide` |
| Domain | .guide 后缀，包含精确匹配关键词 "boundless black 2 guide" |
| Canonical | 每个页面设置 canonical 到自身 |
| Robots.txt | 允许全部爬取，禁止爬取 `/api/` |
| Sitemap | 动态生成，按更新频率分组：patch notes（每日）→ 区域页（每周）→ 宝可梦详情（每月） |
| hreflang | 暂时只做 en，但预留 `/es/` `/it/` `/fr/` 结构 |
| OG Tags | 每页设置 og:title / og:description / og:image / og:url |
| 结构化数据 | 宝可梦详情页用 `VideoGame` schema（Game title + Character），区域页用 `Place` schema |

### 6.2 Title 公式汇总

| 页面类型 | Title |
|---------|-------|
| 首页 | `Boundless Black 2 — Complete Guide: All 1025 Pokémon, Routes & Updates` |
| Pokédex 列表 | `Boundless Black 2 Pokédex — All 1025 Pokémon List` |
| 宝可梦详情 | `<Name> Pokédex: stats, moves, evolution & locations | Boundless Black 2 Guide` |
| Routes 列表 | `Boundless Black 2 Routes — Where to Catch Every Pokémon (156 Areas)` |
| 区域详情 | `<Region Name> — Where to catch Pokémon | Boundless Black 2 Guide` |
| Patch Notes | `Boundless Black 2 v<ver> Patch Notes — What's New & Should You Restart?` |
| Mega Evolution | `Boundless Black 2 Mega Evolution List — All Mega Pokémon` |

### 6.3 Meta Description 模板

| 页面类型 | Description |
|---------|------------|
| 宝可梦详情 | `Learn how to catch <Name> in Boundless Black 2 — full stats, evolution chain, move pool, locations and type defenses. Updated for v1.0.8.` |
| 区域详情 | `All wild Pokémon encounters at <Region Name> — encounter rates, level ranges and methods (Grass, Surfing, Fishing). Complete Boundless Black 2 route guide.` |
| Patch Notes | `Full changelog for Boundless Black 2 v<ver>. New Pokémon, encounter changes, balance updates, bug fixes and save migration guide.` |

### 6.4 内链策略

- 每只宝可梦详情页 → 回链到其所有出现的区域详情页
- 每个区域详情页 → 回链到其所有宝可梦详情页
- 进化链节点互相链接
- 版本更新页 → 改动涉及的宝可梦/区域页面双向回链
- 列表页（/pokedex/ /routes/）→ 所有子页面

### 6.5 关键词覆盖（按搜索量排序）

| 长尾词 | 落地页 |
|--------|--------|
| `<宝可梦名> where to catch` | `/pokedex/<slug>/#locations` |
| `<宝可梦名> how to evolve` | `/pokedex/<slug>/#evolution` |
| `<宝可梦名> stats` | `/pokedex/<slug>/#stats` |
| `<区域名> pokemon` | `/routes/<slug>/` |
| `boundless black 2 patch notes` | `/patch/` |
| `boundless black 2 v1.0.9 changes` | `/patch/1-0-9/` |
| `boundless black 2 starter guide` | `/`（首页 Hero 模块） |
| `boundless black 2 save migration` | `/patch/1-0-9/#migration` |

---

## 七、技术栈建议

| 层面 | 选择 | 理由 |
|------|------|------|
| 框架 | Astro | 纯静态生成，SEO 友好，支持 MDX 内容页 |
| 数据层 | 本地 JSON + Astro Content Collections | 开发者文档 HTML 解析成 JSON，存 `data/` 目录 |
| 部署 | Cloudflare Pages / Netlify | 免费、CDN 全球加速、自动 HTTPS |
| 图片 | 公开 CDN 或自建 CDN | 宝可梦 sprite 和立绘需热链，建议用 Showdown CDN 或存放 GitHub/Cloudflare R2 |
| 样式 | Tailwind CSS | 快速搭建、组件化、响应式 |
| 图标 | Lucide | 开箱即用 |

### 项目结构

```
boundlessblack2.guide/
├── astro.config.mjs
├── public/
│   ├── robots.txt
│   ├── sitemap.xml
│   └── favicon.svg
├── src/
│   ├── layouts/
│   │   ├── BaseLayout.astro         ← 全站公共布局（Header + Footer + Breadcrumb）
│   │   ├── PokemonLayout.astro      ← 宝可梦详情页布局
│   │   ├── RegionLayout.astro       ← 区域详情页布局
│   │   └── PatchLayout.astro        ← 版本更新页布局
│   ├── components/
│   │   ├── Header.astro
│   │   ├── Footer.astro
│   │   ├── PokemonCard.astro
│   │   ├── RegionCard.astro
│   │   ├── StatsTable.astro
│   │   ├── TypeChart.astro
│   │   ├── EvolutionChart.astro
│   │   ├── LocationTable.astro
│   │   ├── EncounterTable.astro
│   │   └── Breadcrumb.astro
│   ├── data/
│   │   ├── pokemon.json             ← 解析后的宝可梦数据
│   │   ├── regions.json             ← 区域数据
│   │   ├── encounters.json          ← 遭遇数据（region × pokemon × method）
│   │   ├── evolutions.json          ← 进化链
│   │   ├── patches.json             ← 版本更新
│   │   └── meta.json                ← 站点元数据、版本号、最后更新时间
│   ├── content/
│   │   └── patches/                 ← 每个版本一个 MDX 文件，便于手动写 changelog
│   │       ├── 1-0-8.mdx
│   │       └── 1-0-9.mdx
│   ├── pages/
│   │   ├── index.astro              ← 首页
│   │   ├── pokedex/
│   │   │   ├── index.astro          ← 列表
│   │   │   └── [slug].astro         ← 详情（动态路由，1,025 页）
│   │   ├── routes/
│   │   │   ├── index.astro          ← 总览（tab 切换）
│   │   │   ├── unova-pre-game.astro
│   │   │   ├── unova-post-game.astro
│   │   │   ├── johto.astro
│   │   │   └── [slug].astro         ← 区域详情（动态路由，156 页）
│   │   ├── mega-evolution/
│   │   ├── evolutions/
│   │   ├── legendaries/
│   │   ├── regional-forms/
│   │   ├── patch/
│   │   │   ├── index.astro          ← 版本列表
│   │   │   └── [slug].astro         ← 版本详情（动态路由）
│   │   ├── features/
│   │   └── release-date/
│   └── utils/
│       ├── seo.ts                   ← Title/Description 生成工具
│       ├── slug.ts                  ← slug 生成工具
│       └── encounters.ts            ← 遭遇数据查询工具
└── scripts/
    └── parse-docs.py                ← 开发者文档 HTML → JSON 数据脚本
```

---

## 八、实施路线图

### Phase 1：基础建站（Day 1-3）

| Day | 任务 | 交付物 |
|-----|------|--------|
| 1 | 注册域名、Astro 脚手架、Tailwind 配置、公共布局（Header/Footer/Breadcrumb） | 可本地启动的空站点 |
| 2 | 写 `scripts/parse-docs.py`，抓取开发者文档 HTML 解析出 pokemon/encounter/evolution JSON | `data/*.json` 全部就位 |
| 3 | 首页布局 + Pokédex 列表页 + 宝可梦详情页模板（渲染 Bulbasaur 做验证） | 3 个页面可访问 |

### Phase 2：批量生成（Day 4-10）

| Day | 任务 | 交付物 |
|-----|------|--------|
| 4-5 | 区域数据解析 + Routes 列表页 + 区域详情页模板 | 3 条 pre-game 区域详情可访问 |
| 6-7 | 进化链模块 + 属性相克表 + Base Stats 表 | 宝可梦详情页 3 个核心模块完成 |
| 8 | Moves 表 + Locations 表（遭遇反向关联） | 详情页所有表格就位 |
| 9-10 | 批量生成全部 1,025 只宝可梦详情页 + 156 个区域页 | 全站页面生成成功 |

### Phase 3：SEO 上线（Day 11-15）

| Day | 任务 | 交付物 |
|-----|------|--------|
| 11 | Title/Description 公式落地 + OG Tags + canonical | 每页 SEO 完整 |
| 12 | sitemap.xml + robots.txt | 搜索引擎可爬取 |
| 13 | 部署 Cloudflare Pages + 验证 Google Search Console | 站点上线 |
| 14 | 提交 sitemap + 手动提交前 50 个页面 | 被 Google 收录 |
| 15 | 写 v1.0.9 Patch Notes 模板（MDX） | Patch Notes 结构就位 |

### Phase 4：持续更新（Day 16+）

- **每次游戏版本更新**：1 天内出 `/patch/<version>/` 页面 + 更新所有相关数据页
- **每周**：检查竞品站更新、补充遗漏的区域/宝可梦数据
- **每月**：扩展多语言（先做 `/es/`）、Living Dex 工具、更丰富的搜索筛选

---

## 九、不做的事（MVP 边界）

| 不做 | 原因 |
|------|------|
| Living Dex 前端工具 | 竞品投了工期但卡免费 30 个限制，你 30 天内不该花时间在这；可以 Phase 4 后期考虑 |
| 多语言（/es/ /it/ /fr/） | 竞品只翻了首页，你也先把英文做透；预留路由结构即可 |
| ROM 文件下载 | 只做数据页、下载指引，不放 ROM；法律风险 |
| 用户账户系统 | 全站静态，不需要登录 |
| 评论/社区 | 不做，聚焦 SEO 数据页 |

---

## 十、风险 & 对策

| 风险 | 概率 | 对策 |
|------|------|------|
| 竞品（boundlessblack2.com）已经占精确匹配域名且在增补内容 | 高 | 不跟它抢域名，凭**页数和更新频率**赢；1,200+ URL vs 21 URL，Google 必然给你更高权重 |
| 开发者文档结构变化导致解析脚本失效 | 中 | 每次更新时手动 diff 检查，保留原始 HTML 备份 |
| 游戏版本更新频率不确定 | 中 | 主动关注 Magickappy 的 GitHub releases 和 Discord；v1.0.8 到 v1.0.9 之间有空档就做 patch notes 模板预填充 |
| 数据准确性争议 | 低 | 所有遭遇数据标注 `Data source: Developer Documentation v1.0.8`；若玩家反馈不一致，留可编辑入口或注释区 |
| 图片资源版权 | 低 | 宝可梦 sprite 属于 Game Freak / Nintendo，但社区惯例是 Showdown CDN 热链；立绘若有版权风险可先不放 |
