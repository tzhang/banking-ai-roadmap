#!/usr/bin/env python3
"""Generate branch-manager AI diagram v2 — 7 modules with regulatory coverage."""
import json

# ---- Config: 7-module structure ----
# 168px columns with 10px gaps, starting at x=20
COLS = [
    {"id": "biz",  "label": "经营业绩", "weight": "35%", "x": 20},
    {"id": "risk", "label": "风险管理", "weight": "20%", "x": 198},
    {"id": "comp", "label": "合规案防", "weight": "12%", "x": 376},
    {"id": "team", "label": "团队管理", "weight": "12%", "x": 554},
    {"id": "ops",  "label": "运营消保", "weight": "12%", "x": 732},
    {"id": "safe", "label": "安全保卫", "weight": "5%",  "x": 910},
    {"id": "party","label": "党建",     "weight": "4%",  "x": 1088},
]

LEVELS = {
    "green":  ("完全替代",   "c-ai-full"),
    "blue":   ("大幅增强",   "c-ai-enhanced"),
    "orange": ("辅助决策",   "c-ai-assist"),
    "gray":   ("暂不可替代", "c-ai-human"),
}

ITEMS = {
    "biz": [
        ("存款到期提醒·续存营销", "green"),
        ("贷前尽调报告·初稿生成", "blue"),
        ("理财/保险·精准推荐", "blue"),
        ("客户流失预警·挽留策略", "green"),
        ("对公客户·商机发现", "blue"),
        ("供应链四流合一核验", "blue"),
        ("大客户关系·情感连接", "gray"),
    ],
    "risk": [
        ("贷后资金用途·自动追踪", "green"),
        ("企业经营异常·持续监测", "green"),
        ("柜面交易·实时反欺诈", "green"),
        ("抵押物价值·定期跟踪", "blue"),
        ("员工异常行为·智能排查", "blue"),
        ("不良催收·策略推荐", "orange"),
        ("复杂信贷·最终审批判断", "gray"),
    ],
    "comp": [
        ("KYC资料·完整性检查", "green"),
        ("可疑交易·AI初筛降误报", "blue"),
        ("整改台账·销号管理", "green"),
        ("制度清单+流程图谱", "green"),
        ("案件防控·演练与报告", "orange"),
        ("监管检查·材料组织", "blue"),
        ("监管突击·现场应对", "gray"),
    ],
    "team": [
        ("晨会内容·自动生成", "green"),
        ("员工绩效·自动整合", "green"),
        ("合规培训·自动考核", "green"),
        ("任职资格·比对预警", "green"),
        ("产品知识培训·AI生成", "blue"),
        ("团队文化·员工谈心", "gray"),
        ("", ""),
    ],
    "ops": [
        ("现金库存·智能预测", "green"),
        ("排班调度·最优编排", "green"),
        ("客户投诉·48h闭环", "green"),
        ("消保首问负责·超时预警", "blue"),
        ("ATM加钞·计划优化", "green"),
        ("声誉事件·危机处理", "gray"),
        ("", ""),
    ],
    "safe": [
        ("安防设施·IoT巡检", "green"),
        ("消防设备·状态监控", "green"),
        ("押运交接·AI监督", "blue"),
        ("应急演练·计划管理", "orange"),
        ("安保事件·现场处置", "gray"),
        ("", ""),
        ("", ""),
    ],
    "party": [
        ("主题党日·计划生成", "green"),
        ("党员学习·材料推送", "green"),
        ("党建考核·自动统计", "green"),
        ("谈心谈话·台账管理", "blue"),
        ("意识形态·舆情监控", "orange"),
        ("", ""),
        ("", ""),
    ],
}

PHASES = [
    {"label": "Phase 1 · 1-3月 基础建设", "color": "green",
     "items": ["合规审查+数据安全评估", "晨会Dashboard试点", "制度图谱+合规问答Agent", "监管报表半自动化"]},
    {"label": "Phase 2 · 3-6月 试点验证", "color": "blue",
     "items": ["贷后监控+流失预警Agent", "KYC自动检查+反洗钱AI", "消保48h跟踪+投诉归因", "内部审计签报+ROI测算"]},
    {"label": "Phase 3 · 6-12月 规模推广", "color": "orange",
     "items": ["营销全流程+对公商机Agent", "安防IoT+押运AI监督", "案防演练+整改销号闭环", "排班现金联合自动优化"]},
]

STATS = [
    ("经营业绩", "85%"),
    ("风险管理", "80%"),
    ("合规案防", "80%"),
    ("运营消保", "80%"),
    ("团队管理", "60%"),
    ("安全保卫", "75%"),
    ("党建", "50%"),
    ("总体", "~75%"),
]

NODE_W, NODE_H = 168, 36
HEADER_H = 42
START_Y = 108
GAP_Y = 41

# ---- SVG helpers ----
def node(x, y, w, h, css_class, label, sublabel):
    cx = x + w / 2
    display = label if len(label) <= 10 else label[:9] + "…"
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" class="c-mask"/>\n'
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" class="{css_class}" stroke-width="1.5"/>\n'
        f'<text x="{cx}" y="{y+15}" class="t-primary" font-size="10" font-weight="600" text-anchor="middle">{display}</text>\n'
        f'<text x="{cx}" y="{y+28}" class="t-muted" font-size="7.5" text-anchor="middle">{sublabel}</text>'
    )

def header_node(x, y, w, h, label, sublabel):
    cx = x + w / 2
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" class="c-mask"/>\n'
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" class="c-cloud" stroke-width="2"/>\n'
        f'<text x="{cx}" y="{y+17}" class="t-primary" font-size="11" font-weight="700" text-anchor="middle">{label}</text>\n'
        f'<text x="{cx}" y="{y+33}" class="t-cloud" font-size="9" font-weight="600" text-anchor="middle">{sublabel}</text>'
    )

def svg():
    parts = []
    vb_w = 1420

    # Root
    parts.append(node(560, 22, 260, 48, "c-backend", "支行行长履职全景", "行长 100% (NFRA 2025令对标)"))

    # Connections
    root_cx, root_cy = 690, 70
    for col in COLS:
        px = col["x"] + NODE_W / 2
        parts.append(f'<line x1="{root_cx}" y1="{root_cy}" x2="{px}" y2="{START_Y}" class="a-emphasis" stroke-width="1.5" marker-end="url(#arrowhead-emphasis)"/>')

    # Pillar headers + items + regions
    max_item_y = 0
    for col in COLS:
        cid, x = col["id"], col["x"]
        parts.append(header_node(x, START_Y, NODE_W, HEADER_H, col["label"], f'权重 {col["weight"]}'))
        items = ITEMS[cid]
        for i, (label, level) in enumerate(items):
            if not label: continue
            y = START_Y + HEADER_H + 12 + i * GAP_Y
            lvl_label, css_class = LEVELS[level]
            parts.append(node(x, y, NODE_W, NODE_H, css_class, label, lvl_label))
            max_item_y = max(max_item_y, y + NODE_H)

    # Region boundaries (rx offset -4, rw +8 = 2px gap between adjacent regions)
    region_top = START_Y - 8
    region_bottom = max_item_y + 20
    for col in COLS:
        rx, rw = col["x"] - 4, NODE_W + 8
        parts.append(f'<rect x="{rx}" y="{region_top}" width="{rw}" height="{region_bottom - region_top}" rx="8" class="c-region" stroke-width="1" fill-opacity="0.06"/>')

    section2_y = region_bottom + 55

    # ---- AI替代率总览 (horizontal bar chart below columns) ----
    panel_y = section2_y
    panel_h = 175
    panel_w = 1360
    panel_x = 30

    parts.append(f'<rect x="{panel_x}" y="{panel_y}" width="{panel_w}" height="{panel_h}" rx="10" class="c-mask"/>')
    parts.append(f'<rect x="{panel_x}" y="{panel_y}" width="{panel_w}" height="{panel_h}" rx="10" class="c-backend" stroke-width="1.5" fill-opacity="0.1"/>')
    parts.append(f'<text x="{panel_x+30}" y="{panel_y+24}" class="t-primary" font-size="12" font-weight="700">AI替代率总览</text>')

    # Legend inside panel (top-right)
    leg_items = [("green","完全替代"),("blue","大幅增强"),("orange","辅助决策"),("gray","暂不可替代")]
    for li, (color, desc) in enumerate(leg_items):
        lx = panel_x + panel_w - 260 + li * 66
        ly = panel_y + 12
        css = LEVELS[color][1]
        parts.append(f'<rect x="{lx}" y="{ly}" width="10" height="10" rx="2" class="{css}" stroke-width="1"/>')
        parts.append(f'<text x="{lx+13}" y="{ly+9}" class="t-muted" font-size="7.5">{desc}</text>')

    # Bars: 2 rows x 4 columns
    bar_w = 280
    bar_h = 16
    bar_gap_x = 40
    bar_gap_y = 22
    bar_start_x = panel_x + 30
    bar_start_y = panel_y + 48

    for i, (name, pct) in enumerate(STATS):
        row, col_i = divmod(i, 4)
        bx = bar_start_x + col_i * (bar_w + bar_gap_x)
        by = bar_start_y + row * bar_gap_y
        clean = pct.replace("~", "").replace("%", "")
        bw = int(clean) * 1.8 if clean.isdigit() else 100
        bar_color = "var(--ai-full-stroke)" if i < 4 else "var(--ai-enhanced-stroke)" if i < 6 else "var(--ai-human-stroke)"
        # Label
        parts.append(f'<text x="{bx}" y="{by+12}" class="t-muted" font-size="9">{name}</text>')
        # Bar
        parts.append(f'<rect x="{bx+56}" y="{by+1}" width="{bw}" height="{bar_h}" rx="3" fill="{bar_color}" opacity="0.7"/>')
        # Value inside bar
        parts.append(f'<text x="{bx+58+bw}" y="{by+12}" class="t-primary" font-size="9" font-weight="700">{pct}</text>')

    section3_y = panel_y + panel_h + 35

    # ---- Phase section ----
    parts.append(f'<text x="30" y="{section3_y+14}" class="t-primary" font-size="14" font-weight="700">三阶段实施路径</text>')
    phase_start_y = section3_y + 30
    pw_total = 1340
    pw_each = pw_total // 3

    for pi, phase in enumerate(PHASES):
        px = 30 + pi * (pw_each + 10)
        py = phase_start_y
        css = LEVELS[phase["color"]][1]
        parts.append(f'<rect x="{px}" y="{py}" width="{pw_each}" height="72" rx="8" class="c-mask"/>')
        parts.append(f'<rect x="{px}" y="{py}" width="{pw_each}" height="72" rx="8" class="{css}" stroke-width="1.5" fill-opacity="0.1"/>')
        parts.append(f'<text x="{px+14}" y="{py+20}" class="t-primary" font-size="11" font-weight="700">{phase["label"]}</text>')
        nitems = len(phase["items"])
        badge_w = (pw_each - 30 - (nitems - 1) * 6) // nitems
        for ii, item in enumerate(phase["items"]):
            ix = px + 14 + ii * (badge_w + 6)
            iy = py + 38
            parts.append(f'<rect x="{ix}" y="{iy}" width="{badge_w}" height="22" rx="4" class="c-mask"/>')
            parts.append(f'<rect x="{ix}" y="{iy}" width="{badge_w}" height="22" rx="4" class="{css}" stroke-width="1.5"/>')
            parts.append(f'<text x="{ix+badge_w/2}" y="{iy+15}" class="t-primary" font-size="8.5" font-weight="500" text-anchor="middle">{item}</text>')

    phase_end_y = phase_start_y + 85

    # Core message
    msg_y = phase_end_y + 18
    msg_w = 1360
    parts.append(f'<rect x="30" y="{msg_y}" width="{msg_w}" height="34" rx="7" class="c-mask"/>')
    parts.append(f'<rect x="30" y="{msg_y}" width="{msg_w}" height="34" rx="7" class="c-backend" stroke-width="1.5" fill-opacity="0.12"/>')
    parts.append(f'<text x="{30+msg_w/2}" y="{msg_y+22}" class="t-primary" font-size="11" font-weight="600" text-anchor="middle">'
                 '核心逻辑: AI吃掉「信息收集+分析」→ 行长聚焦「判断+关系+案防第一责任」→ 七维覆盖NFRA 2025监管要求</text>')

    total_h = msg_y + 60
    return f"""<svg viewBox="0 0 {vb_w} {total_h}" role="img" aria-label="支行行长履职全景 x AI应用地图 v2">
    <defs>
      <marker id="arrowhead" markerWidth="10" markerHeight="7" refX="9" refY="3.5" orient="auto"><polygon points="0 0, 10 3.5, 0 7" class="m-default"/></marker>
      <marker id="arrowhead-emphasis" markerWidth="10" markerHeight="7" refX="9" refY="3.5" orient="auto"><polygon points="0 0, 10 3.5, 0 7" class="m-emphasis"/></marker>
      <pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M 40 0 L 0 0 0 40" class="c-grid" stroke-width="0.5"/></pattern>
    </defs>
    <rect width="100%" height="100%" fill="url(#grid)"/>
""" + "\n".join(parts) + "\n</svg>"


def full_html():
    svg_content = svg()
    with open("/Users/tao/.claude/skills/archify/assets/template.html") as f:
        template = f.read()

    svg_start = template.find("<!-- ARCHIFY:SVG_SLOT_START -->")
    svg_end = template.find("<!-- ARCHIFY:SVG_SLOT_END -->")
    new_html = template[:svg_start + len("<!-- ARCHIFY:SVG_SLOT_START -->")] + "\n" + svg_content + "\n" + template[svg_end:]

    new_html = new_html.replace("[PROJECT NAME] Architecture", "支行行长履职全景 × AI应用地图 v2")
    new_html = new_html.replace("[PROJECT NAME] Architecture Diagram", "支行行长履职全景 × AI应用地图 v2")
    new_html = new_html.replace("[PROJECT NAME] architecture diagram", "支行行长履职全景 × AI应用地图 v2")
    new_html = new_html.replace("<h1>[PROJECT NAME] Architecture</h1>", "<h1>支行行长履职全景 × AI应用地图 v2（七维对标NFRA 2025令）</h1>")
    new_html = new_html.replace("[Subtitle description]", "七大职能模块 · 四色AI可替代性编码 · 监管全覆盖 · 三阶段实施路径")
    new_html = new_html.replace("[Project Name] &bull; [Additional metadata]", "支行行长AI应用地图 v2 &bull; NFRA 2025/1号令对标 &bull; 2026年6月")

    cards_html = """
    <div class="cards">
      <div class="card"><div class="card-header"><div class="card-dot emerald"></div><h3>AI可替代性 · 四色分级</h3></div><ul>
        <li>&bull; 完全替代 (绿): AI全接管，人类只需监督</li>
        <li>&bull; 大幅增强 (蓝): AI做80%工作，人做20%判断</li>
        <li>&bull; 辅助决策 (橙): AI提供分析与建议</li>
        <li>&bull; 暂不可替代 (灰): 需要人的在场、关系或判断</li></ul></div>
      <div class="card"><div class="card-header"><div class="card-dot cyan"></div><h3>实施路径（需合规+审计并行）</h3></div><ul>
        <li>&bull; Phase 1 (1-3月): 合规审查先行→低风险试点→数据安全评估</li>
        <li>&bull; Phase 2 (3-6月): 试点验证→内部审计签报→ROI测算</li>
        <li>&bull; Phase 3 (6-12月): 规模推广→全流程闭环→监管报备</li>
        <li>&bull; 关键前提: 每阶段须完成合规+审计+数据安全三重签报</li></ul></div>
      <div class="card"><div class="card-header"><div class="card-dot amber"></div><h3>AI无法替代的25%</h3></div><ul>
        <li>&bull; 大客户的关系维护与情感连接</li>
        <li>&bull; 复杂信贷"要不要放"的最终判断</li>
        <li>&bull; 案防第一责任人的法律责任承担</li>
        <li>&bull; 监管突击检查现场应对、危机处理</li></ul></div>
    </div>"""

    cs = new_html.find("<!-- ARCHIFY:CARDS_SLOT_START -->")
    ce = new_html.find("<!-- ARCHIFY:CARDS_SLOT_END -->")
    new_html = new_html[:cs + len("<!-- ARCHIFY:CARDS_SLOT_START -->")] + "\n" + cards_html + "\n" + new_html[ce:]

    custom_css = """
    :root, [data-theme="dark"] {
      --ai-full-fill: rgba(52,211,153,0.35); --ai-full-stroke: #34d399;
      --ai-enhanced-fill: rgba(56,189,248,0.35); --ai-enhanced-stroke: #38bdf8;
      --ai-assist-fill: rgba(251,146,60,0.35); --ai-assist-stroke: #fb923c;
      --ai-human-fill: rgba(148,163,184,0.3); --ai-human-stroke: #94a3b8;
    }
    [data-theme="light"] {
      --ai-full-fill: rgba(5,150,105,0.2); --ai-full-stroke: #059669;
      --ai-enhanced-fill: rgba(2,132,199,0.2); --ai-enhanced-stroke: #0284c7;
      --ai-assist-fill: rgba(234,88,12,0.2); --ai-assist-stroke: #ea580c;
      --ai-human-fill: rgba(100,116,139,0.2); --ai-human-stroke: #64748b;
    }
    .c-ai-full{fill:var(--ai-full-fill);stroke:var(--ai-full-stroke)}
    .c-ai-enhanced{fill:var(--ai-enhanced-fill);stroke:var(--ai-enhanced-stroke)}
    .c-ai-assist{fill:var(--ai-assist-fill);stroke:var(--ai-assist-stroke)}
    .c-ai-human{fill:var(--ai-human-fill);stroke:var(--ai-human-stroke)}
    @media print{:root,[data-theme="dark"],[data-theme="light"]{
      --ai-full-fill:rgba(5,150,105,.2);--ai-full-stroke:#059669;
      --ai-enhanced-fill:rgba(2,132,199,.2);--ai-enhanced-stroke:#0284c7;
      --ai-assist-fill:rgba(234,88,12,.2);--ai-assist-stroke:#ea580c;
      --ai-human-fill:rgba(100,116,139,.2);--ai-human-stroke:#64748b;
    }}
    """
    se = new_html.find("</style>")
    new_html = new_html[:se] + "\n" + custom_css + "\n" + new_html[se:]
    return new_html


if __name__ == "__main__":
    with open("/Users/tao/AI_worksapce/cc-x-com/branch-manager-ai.html", "w") as f:
        f.write(full_html())
    print("v2 generated: branch-manager-ai.html")
