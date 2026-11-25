# -*- coding: utf-8 -*-
"""
=============================================================================
 邢宇技术博客 · 构建脚本（拼图系统核心）
=============================================================================
 用法：  python build.py
 作用：  读 data/projects.json + data/posts/{id}.html，自动生成：
          · index.html            首页（卡片/筛选/统计全部数据驱动）
          · posts/{id}.html       每篇文章（统一模板 + 正文片段）
          · assets/img/p-*.svg    每篇专属配图（参数化模板，零手写）
          · assets/app.js         全站共享交互（主题/进度/筛选/进场/目录高亮）

 新增项目只需 3 步：
   1) data/projects.json 里复制一个对象，改 id/title/cat/... 和 art 配置
   2) data/posts/{id}.html 写正文（<h1> ... 章节，正常 HTML）
   3) 运行 python build.py
=============================================================================
"""
import io, os, re, json, html as H

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = json.load(io.open(os.path.join(ROOT, 'data', 'projects.json'), encoding='utf-8'))
POSTS = DATA['projects']
SITE = DATA['site']
CATS = DATA['categories']


def w(rel, content):
    p = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    io.open(p, 'w', encoding='utf-8').write(content)


# =============================================================================
# 1) 配图模板：统一版式 + 按 art.kind 切换的核心图形构件
# =============================================================================
CARD_TPL = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 540" width="720" height="540">
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="__C1__"/><stop offset="1" stop-color="__C2__"/></linearGradient>
<marker id="ar" markerWidth="9" markerHeight="9" refX="8" refY="3" orient="auto" markerUnits="strokeWidth"><path d="M0,0 L0,6 L9,3 z" fill="__MAIN__"/></marker>
<filter id="sh" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="3" stdDeviation="4" flood-color="__MAIN__" flood-opacity="0.16"/></filter>
</defs>
<style>
text{font-family:system-ui,'Microsoft YaHei','PingFang SC',sans-serif}
.tt{font-size:15px;font-weight:700;fill:__MAIN__}
.lb{font-size:14px;font-weight:600;fill:#334155}
.sm{font-size:12px;fill:#64748b}
.dt{font-size:10px;fill:#94a3b8}
.nv{font-size:25px;font-weight:800;fill:__MAIN__}
.nl{font-size:12px;fill:#64748b}
.wn{font-size:13px;font-weight:700;fill:#fff}
</style>
<rect width="720" height="540" fill="url(#bg)"/>
<rect width="720" height="7" fill="__MAIN__"/>
<rect x="34" y="30" width="__BADGEW__" height="30" rx="15" fill="#fff" fill-opacity="0.85"/>
<text x="50" y="50" class="tt">__BADGE__</text>
__BODY__
<line x1="34" y1="456" x2="686" y2="456" stroke="#cbd5e1" stroke-width="1"/>
__DATA__
</svg>
'''


def badge_w(s):
    return sum(15 if ord(c) > 0x2e80 else 8 for c in s) + 34


def data_block(metrics):
    out = []
    for x, m in zip([128, 360, 592], metrics[:3]):
        out.append('<text x="%d" y="495" class="nv" text-anchor="middle">%s</text>' % (x, H.escape(str(m['n']))))
        out.append('<text x="%d" y="518" class="nl" text-anchor="middle">%s</text>' % (x, H.escape(str(m['l']))))
    return '\n'.join(out)


def art_wave(main):
    return '''
<path d="M60 418 Q 200 382 320 412 T 620 400" fill="none" stroke="{m}" stroke-width="4" stroke-dasharray="10 8" opacity="0.45"/>
<rect x="178" y="146" width="220" height="182" rx="28" fill="#fff" stroke="{m}" stroke-width="3" filter="url(#sh)"/>
<rect x="168" y="136" width="34" height="58" rx="10" fill="{m}"/><rect x="374" y="136" width="34" height="58" rx="10" fill="{m}"/>
<rect x="168" y="282" width="34" height="58" rx="10" fill="{m}"/><rect x="374" y="282" width="34" height="58" rx="10" fill="{m}"/>
<circle cx="238" cy="192" r="15" fill="#fef3c7" stroke="{m}" stroke-width="2"/><circle cx="338" cy="192" r="15" fill="#fef3c7" stroke="{m}" stroke-width="2"/>
<rect x="238" y="236" width="104" height="60" rx="8" fill="{m}"/><text x="290" y="274" class="wn" text-anchor="middle">MCU 5ms</text>
<text x="290" y="352" class="sm" text-anchor="middle">RGBW 颜色传感</text>
<rect x="450" y="168" width="216" height="146" rx="12" fill="#fff" stroke="{m}" stroke-width="2"/>
<text x="464" y="190" class="sm">示波器 · 电机启动瞬间</text>
<path d="M464 246 Q 486 196 508 246 T 552 246 T 596 246 T 648 246" fill="none" stroke="#ef4444" stroke-width="2.4"/>
<path d="M464 284 Q 486 276 508 284 T 552 284 T 596 284 T 648 284" fill="none" stroke="{m}" stroke-width="2.4"/>
<text x="464" y="304" class="dt">第一反应调参数，真因在供电/判据/接线</text>'''.replace('{m}', main)


def art_funnel(main):
    return '''
<text x="56" y="126" class="lb">多平台岗位</text>
<rect x="56" y="142" width="124" height="44" rx="8" fill="#fff" stroke="{m}" stroke-width="2"/><text x="118" y="170" class="sm" text-anchor="middle">BOSS / 智联</text>
<rect x="56" y="194" width="124" height="44" rx="8" fill="#fff" stroke="{m}" stroke-width="2"/><text x="118" y="222" class="sm" text-anchor="middle">猎聘 / 51job</text>
<rect x="56" y="246" width="124" height="44" rx="8" fill="#fff" stroke="{m}" stroke-width="2"/><text x="118" y="274" class="sm" text-anchor="middle">实习僧</text>
<line x1="182" y1="218" x2="242" y2="218" stroke="{m}" stroke-width="3" marker-end="url(#ar)"/>
<path d="M248 138 L398 138 L350 222 L350 282 L298 302 L298 222 Z" fill="#fff" stroke="{m}" stroke-width="3" filter="url(#sh)"/>
<text x="323" y="186" class="lb" text-anchor="middle">规则筛</text><text x="323" y="210" class="sm" text-anchor="middle">+ 项目打分</text>
<line x1="400" y1="218" x2="462" y2="218" stroke="{m}" stroke-width="3" marker-end="url(#ar)"/>
<text x="470" y="126" class="lb">可核验看板</text>
<rect x="470" y="144" width="192" height="12" rx="6" fill="#c7d2fe"/><rect x="470" y="144" width="162" height="12" rx="6" fill="{m}"/>
<rect x="470" y="174" width="192" height="12" rx="6" fill="#c7d2fe"/><rect x="470" y="174" width="122" height="12" rx="6" fill="{m}"/>
<rect x="470" y="204" width="192" height="12" rx="6" fill="#c7d2fe"/><rect x="470" y="204" width="80" height="12" rx="6" fill="{m}"/>
<rect x="470" y="234" width="192" height="12" rx="6" fill="#c7d2fe"/><rect x="470" y="234" width="46" height="12" rx="6" fill="{m}"/>
<text x="470" y="282" class="sm">覆盖率 vs LLM 分数 → 戳穿虚高</text>'''.replace('{m}', main)


def art_gate(main):
    return '''
<rect x="48" y="158" width="122" height="152" rx="10" fill="#fff" stroke="{m}" stroke-width="2.5" filter="url(#sh)"/>
<text x="109" y="186" class="lb" text-anchor="middle">写稿+去味</text>
<line x1="66" y1="208" x2="152" y2="208" stroke="#fcd34d" stroke-width="4" stroke-linecap="round"/>
<line x1="66" y1="228" x2="152" y2="228" stroke="#fcd34d" stroke-width="4" stroke-linecap="round"/>
<line x1="66" y1="248" x2="132" y2="248" stroke="#fcd34d" stroke-width="4" stroke-linecap="round"/>
<line x1="172" y1="234" x2="216" y2="234" stroke="{m}" stroke-width="3" marker-end="url(#ar)"/>
<rect x="220" y="168" width="120" height="132" rx="10" fill="#fff" stroke="{m}" stroke-width="2.5"/>
<rect x="220" y="168" width="120" height="30" rx="10" fill="{m}"/><text x="280" y="189" class="wn" text-anchor="middle">草稿箱</text>
<text x="280" y="238" class="sm" text-anchor="middle">agent 送达</text><text x="280" y="262" class="dt" text-anchor="middle">官方 API</text>
<line x1="366" y1="148" x2="366" y2="322" stroke="#dc2626" stroke-width="3" stroke-dasharray="6 5"/>
<text x="366" y="139" class="sm" text-anchor="middle" fill="#dc2626">人工闸门</text>
<circle cx="428" cy="214" r="22" fill="#fff" stroke="{m}" stroke-width="2.5"/><circle cx="428" cy="207" r="8" fill="{m}"/>
<path d="M412 236 Q428 220 444 236" fill="{m}"/><text x="428" y="272" class="lb" text-anchor="middle">人</text>
<line x1="454" y1="234" x2="498" y2="234" stroke="{m}" stroke-width="3" marker-end="url(#ar)"/>
<rect x="502" y="178" width="152" height="112" rx="12" fill="{m}" filter="url(#sh)"/>
<text x="578" y="224" class="wn" text-anchor="middle" style="font-size:18px">群发 / 发布</text>
<text x="578" y="252" class="dt" text-anchor="middle" fill="#fff">最后一步留给人</text>
<rect x="360" y="342" width="300" height="32" rx="10" fill="#fff" stroke="{m}" stroke-width="1.5"/>
<text x="510" y="363" class="sm" text-anchor="middle">dry-run 双关卡：ERROR 清零才准发</text>'''.replace('{m}', main)


def art_network(main):
    vids = []
    for x, y in [(56,146),(114,146),(56,190),(114,190),(56,234),(114,234)]:
        vids.append('<rect x="%d" y="%d" width="50" height="36" rx="6" fill="#fff" stroke="%s" stroke-width="2"/>' % (x,y,main))
        vids.append('<polygon points="%d,%d %d,%d %d,%d" fill="%s"/>' % (x+21,y+11,x+21,y+25,x+33,y+18,main))
    nodes = [(500,196),(600,172),(628,250),(556,286)]
    edges = [(0,1),(0,2),(0,3),(1,2),(2,3),(3,0)]
    lines = ''.join('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="2" opacity="0.6"/>' % (nodes[a][0],nodes[a][1],nodes[b][0],nodes[b][1],main) for a,b in edges)
    circles = '<circle cx="500" cy="196" r="16" fill="%s"/>' % main
    for x,y in nodes[1:]:
        circles += '<circle cx="%d" cy="%d" r="11" fill="#fff" stroke="%s" stroke-width="2.5"/>' % (x,y,main)
    return '''
<text x="56" y="132" class="lb">220 条视频</text>
%s
<line x1="176" y1="208" x2="222" y2="208" stroke="{m}" stroke-width="3" marker-end="url(#ar)"/>
<rect x="226" y="170" width="132" height="78" rx="10" fill="{m}" filter="url(#sh)"/>
<text x="292" y="203" class="wn" text-anchor="middle">ffmpeg</text><text x="292" y="226" class="wn" text-anchor="middle">+ whisper</text>
<text x="292" y="278" class="sm" text-anchor="middle">转写 → 七维质检</text>
<line x1="360" y1="208" x2="408" y2="208" stroke="{m}" stroke-width="3" marker-end="url(#ar)"/>
<text x="418" y="132" class="lb">1119 篇笔记 · TF-IDF 关联</text>
%s
%s
<text x="500" y="330" class="sm" text-anchor="middle">阈值 0.08→0.15，关联 66→51</text>''' % ('\n'.join(vids), lines, circles) + ''
    # 说明：上面的 %s 已经替换，末尾的 .replace 不需要；但 {m} 要替换


def art_loop(main):
    return '''
<circle cx="150" cy="244" r="70" fill="none" stroke="{m}" stroke-width="3" stroke-dasharray="8 6"/>
<path d="M150 174 A70 70 0 1 1 80 244" fill="none" stroke="{m}" stroke-width="4" marker-end="url(#ar)"/>
<text x="150" y="240" class="tt" text-anchor="middle" style="font-size:22px">8s</text>
<text x="150" y="264" class="sm" text-anchor="middle">拉起</text><text x="150" y="140" class="dt" text-anchor="middle">watchdog 循环</text>
<text x="150" y="336" class="dt" text-anchor="middle">kill -9 也不死</text>
<line x1="222" y1="244" x2="266" y2="244" stroke="{m}" stroke-width="3" marker-end="url(#ar)"/>
<rect x="270" y="176" width="232" height="150" rx="12" fill="#fff" stroke="{m}" stroke-width="3" filter="url(#sh)"/>
<rect x="270" y="176" width="232" height="30" rx="12" fill="{m}"/><text x="386" y="197" class="wn" text-anchor="middle">桌面应用 = 前端</text>
<text x="386" y="248" class="sm" text-anchor="middle">服务常驻进程</text><text x="386" y="278" class="dt" text-anchor="middle">关不掉 · 杀不死</text>
<line x1="504" y1="244" x2="542" y2="244" stroke="{m}" stroke-width="3" marker-end="url(#ar)"/>
<rect x="546" y="184" width="124" height="124" rx="14" fill="#fff" stroke="{m}" stroke-width="2.5"/>
<path d="M608 206 L640 220 L640 250 Q640 280 608 290 Q576 280 576 250 L576 220 Z" fill="{m}" fill-opacity="0.14" stroke="{m}" stroke-width="2"/>
<path d="M592 250 L604 263 L626 236" fill="none" stroke="{m}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
<text x="608" y="332" class="sm" text-anchor="middle">verify_cmd 验收</text>'''.replace('{m}', main)


def art_hub(main, center, agents, note):
    pos = [(118,178),(602,178),(360,410)]
    blocks = []
    for (x,y), name in zip(pos, agents):
        blocks.append('<rect x="%d" y="%d" width="132" height="56" rx="10" fill="#fff" stroke="%s" stroke-width="2.5"/>' % (x-66,y-28,main))
        blocks.append('<text x="%d" y="%d" class="lb" text-anchor="middle">%s</text>' % (x,y+6,name))
    lines = '<line x1="186" y1="178" x2="288" y2="218" stroke="%s" stroke-width="2.5" marker-end="url(#ar)"/>' % main
    lines += '<line x1="534" y1="178" x2="432" y2="218" stroke="%s" stroke-width="2.5" marker-end="url(#ar)"/>' % main
    lines += '<line x1="360" y1="376" x2="360" y2="328" stroke="%s" stroke-width="2.5" marker-end="url(#ar)"/>' % main
    return '''
<text x="360" y="104" class="sm" text-anchor="middle">%s</text>
%s
%s
<circle cx="360" cy="250" r="76" fill="%s" filter="url(#sh)"/>
<text x="360" y="244" class="wn" text-anchor="middle" style="font-size:16px">%s</text>
<text x="360" y="268" class="dt" text-anchor="middle" fill="#fff">%s</text>
<text x="360" y="352" class="sm" text-anchor="middle">%s</text>''' % (note, '\n'.join(blocks), lines, main, center[0], center[1], '统一接口')


def art_film(main):
    return '''
<rect x="48" y="150" width="182" height="162" rx="10" fill="#1e293b"/>
<circle cx="66" cy="170" r="5" fill="#ef4444"/><circle cx="84" cy="170" r="5" fill="#f59e0b"/><circle cx="102" cy="170" r="5" fill="#22c55e"/>
<text x="64" y="204" fill="#7dd3fc" style="font-size:12px;font-family:monospace">&lt;Composition/&gt;</text>
<text x="64" y="228" fill="#cbd5e1" style="font-size:11px;font-family:monospace">frames = 0..120</text>
<text x="64" y="252" fill="#cbd5e1" style="font-size:11px;font-family:monospace">render(localGPU)</text>
<text x="139" y="340" class="sm" text-anchor="middle">Agent 写模板</text>
<line x1="232" y1="230" x2="280" y2="230" stroke="{m}" stroke-width="3" marker-end="url(#ar)"/>
<rect x="284" y="168" width="152" height="124" rx="8" fill="#fff" stroke="{m}" stroke-width="2.5"/>
<rect x="296" y="182" width="58" height="44" rx="5" fill="#ffedd5"/><rect x="362" y="182" width="58" height="44" rx="5" fill="#fed7aa"/>
<rect x="296" y="234" width="58" height="44" rx="5" fill="#fed7aa"/><rect x="362" y="234" width="58" height="44" rx="5" fill="#ffedd5"/>
<text x="360" y="316" class="sm" text-anchor="middle">Remotion 逐帧渲染</text>
<line x1="438" y1="230" x2="486" y2="230" stroke="{m}" stroke-width="3" marker-end="url(#ar)"/>
<rect x="490" y="160" width="180" height="142" rx="12" fill="{m}" filter="url(#sh)"/>
<circle cx="580" cy="216" r="30" fill="#fff" fill-opacity="0.92"/><polygon points="572,200 572,232 598,216" fill="{m}"/>
<text x="580" y="324" class="sm" text-anchor="middle">本地 GPU · 0 元</text>'''.replace('{m}', main)


def art_queue(main):
    return '''
<text x="54" y="126" class="lb">多个写入方</text>
<rect x="54" y="142" width="132" height="44" rx="8" fill="#fff" stroke="{m}" stroke-width="2"/><text x="120" y="170" class="sm" text-anchor="middle">BRAIN</text>
<rect x="54" y="196" width="132" height="44" rx="8" fill="#fff" stroke="{m}" stroke-width="2"/><text x="120" y="224" class="sm" text-anchor="middle">WB</text>
<rect x="54" y="250" width="132" height="44" rx="8" fill="#fff" stroke="{m}" stroke-width="2"/><text x="120" y="278" class="sm" text-anchor="middle">自媒体</text>
<line x1="188" y1="196" x2="226" y2="216" stroke="{m}" stroke-width="2.5" marker-end="url(#ar)"/>
<line x1="188" y1="218" x2="226" y2="226" stroke="{m}" stroke-width="2.5" marker-end="url(#ar)"/>
<line x1="188" y1="272" x2="226" y2="238" stroke="{m}" stroke-width="2.5" marker-end="url(#ar)"/>
<text x="272" y="126" class="lb" text-anchor="middle">队列</text>
<rect x="228" y="152" width="88" height="40" rx="7" fill="{m}"/><rect x="228" y="202" width="88" height="40" rx="7" fill="{m}" opacity="0.7"/><rect x="228" y="252" width="88" height="40" rx="7" fill="{m}" opacity="0.45"/>
<text x="272" y="322" class="dt" text-anchor="middle">顺序消费</text>
<line x1="318" y1="222" x2="368" y2="222" stroke="{m}" stroke-width="3" marker-end="url(#ar)"/>
<circle cx="430" cy="222" r="58" fill="{m}" filter="url(#sh)"/><text x="430" y="216" class="wn" text-anchor="middle" style="font-size:15px">单写者</text><text x="430" y="238" class="dt" text-anchor="middle" fill="#d5f5f0">物理唯一</text>
<line x1="490" y1="222" x2="538" y2="222" stroke="{m}" stroke-width="3" marker-end="url(#ar)"/>
<text x="622" y="150" class="lb" text-anchor="middle">vault 仓库</text>
<ellipse cx="622" cy="192" rx="52" ry="16" fill="{m}"/><path d="M570 192 L570 268 A52 16 0 0 0 674 268 L674 192 Z" fill="{m}" opacity="0.75"/><ellipse cx="622" cy="268" rx="52" ry="16" fill="{m}"/>
<text x="622" y="322" class="sm" text-anchor="middle">git commit + 索引</text>'''.replace('{m}', main)


def art_asr(main):
    return '''
<rect x="48" y="168" width="172" height="124" rx="10" fill="#fff" stroke="{m}" stroke-width="2.5"/>
<path d="M58 230 Q 76 186 94 230 T 130 230 T 166 230 T 202 230" fill="none" stroke="{m}" stroke-width="3"/>
<text x="134" y="314" class="sm" text-anchor="middle">音视频输入</text>
<line x1="222" y1="230" x2="270" y2="230" stroke="{m}" stroke-width="3" marker-end="url(#ar)"/>
<rect x="274" y="178" width="152" height="104" rx="10" fill="{m}" filter="url(#sh)"/>
<text x="350" y="212" class="wn" text-anchor="middle" style="font-size:14px">faster-whisper</text><text x="350" y="236" class="dt" text-anchor="middle" fill="#e0f2fe">CUDA · large-v3</text>
<text x="350" y="314" class="sm" text-anchor="middle">本机 RTX 4060</text>
<line x1="428" y1="230" x2="476" y2="230" stroke="{m}" stroke-width="3" marker-end="url(#ar)"/>
<rect x="480" y="168" width="190" height="124" rx="10" fill="#fff" stroke="{m}" stroke-width="2.5"/>
<line x1="498" y1="202" x2="650" y2="202" stroke="#bae6fd" stroke-width="6" stroke-linecap="round"/>
<line x1="498" y1="222" x2="636" y2="222" stroke="#bae6fd" stroke-width="6" stroke-linecap="round"/>
<line x1="498" y1="242" x2="648" y2="242" stroke="#bae6fd" stroke-width="6" stroke-linecap="round"/>
<line x1="498" y1="262" x2="600" y2="262" stroke="#bae6fd" stroke-width="6" stroke-linecap="round"/>
<text x="575" y="314" class="sm" text-anchor="middle">文字稿输出</text>
<rect x="248" y="352" width="224" height="32" rx="9" fill="#fff" stroke="{m}" stroke-width="1.5"/>
<text x="360" y="373" class="sm" text-anchor="middle">数据不出本机 · 可随便重跑</text>'''.replace('{m}', main)


ART = {
    'wave': art_wave, 'funnel': art_funnel, 'gate': art_gate,
    'network': art_network, 'loop': art_loop, 'film': art_film,
    'queue': art_queue, 'asr': art_asr,
    'hub-orch': lambda m: art_hub(m, ('主 Agent','tools/call'), ['调研员','写手','质检员'], '拆解 · 派发 · 汇总；质检不过就打回'),
    'hub-mcp': lambda m: art_hub(m, ('GroupBus','tools/call'), ['Agent A','Agent B','Agent C'], 'name · desc · schema 三件套，统一 tool 接口'),
}


def build_art(p):
    a = p['art']
    main = a['main']
    body = ART[a['kind']](main)
    # kind=network 的 body 里 %s 已替换但 {m} 未替换，统一处理
    body = body.replace('{m}', main)
    badge = p['no'] + ' · ' + a['badge']
    s = (CARD_TPL
         .replace('__C1__', a['c1']).replace('__C2__', a['c2'])
         .replace('__MAIN__', main)
         .replace('__BADGE__', H.escape(badge)).replace('__BADGEW__', str(badge_w(badge)))
         .replace('__BODY__', body).replace('__DATA__', data_block(p['metrics'])))
    return s


# =============================================================================
# 2) 共享页面片段
# =============================================================================
def nav(out):
    return '''<nav class="site-nav">
  <div class="nav-inner">
    <a class="brand" href="%sindex.html"><span class="brand-mark">XY</span><span>%s</span></a>
    <div class="nav-links">
      <a class="nav-link" href="%sindex.html#about">关于</a>
      <a class="nav-link" href="%sindex.html#posts">文章</a>
      <a class="nav-link" href="%s" target="_blank" rel="noopener">GitHub ↗</a>
      <button class="nav-icon" id="themeBtn" title="切换深浅主题" aria-label="切换深浅主题">◐</button>
    </div>
  </div>
</nav>
<div class="progress" id="progress"></div>''' % (out, SITE['title'], out, out, SITE['github'])


def footer(out):
    return '''<footer class="footer">
  <div>© 2026 邢宇 · <a href="%s">GitHub</a> · <a href="%sindex.html">博客</a></div>
  <div class="fmark">built with vanilla html / css / js · no framework · generated by build.py</div>
</footer>''' % (SITE['github'], out)


def head(title, desc, out):
    return '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>%s</title>
<meta name="description" content="%s">
<meta property="og:title" content="%s">
<meta property="og:description" content="%s">
<meta property="og:type" content="website">
<link rel="stylesheet" href="%sassets/style.css">
<script>try{var t=localStorage.getItem('xy-theme');if(t)document.documentElement.dataset.theme=t}catch(e){}</script>
</head>
<body>''' % (H.escape(title), H.escape(desc), H.escape(title), H.escape(desc), out)


# =============================================================================
# 3) 首页
# =============================================================================
def build_index():
    cards = []
    for p in POSTS:
        cards.append('''    <a class="card reveal" href="posts/%s.html" data-cat="%s" style="--card-accent:%s">
      <div class="card-media"><img class="card-thumb" src="assets/img/%s" alt="" loading="lazy"><span class="media-no">%s</span></div>
      <div class="card-body">
        <div class="card-top"><span class="tag">%s</span><span class="card-date">%s</span></div>
        <h3>%s</h3>
        <p>%s</p>
        <div class="card-foot"><span class="read">%s</span><span class="card-arrow">→</span></div>
      </div>
    </a>''' % (p['id'], p['cat'], p['art']['main'], p['img'], p['no'],
               H.escape(p['tag']), H.escape(p['date']), H.escape(p['title']),
               H.escape(p['desc']), H.escape(p['read'])))
    filters = ''.join('<button class="filter-btn%s" data-filter="%s">%s</button>' %
                      (' active' if c['id']=='all' else '', c['id'], H.escape(c['label'])) for c in CATS)
    stats = ''.join('<div class="stat"><span class="stat-num" data-num="%s">0<span class="plus">%s</span></span><span class="stat-label">%s</span></div>' %
                    (s['n'], H.escape(s['suffix']), H.escape(s['label'])) for s in SITE['stats'])
    chips = ''.join('<span class="chip">%s</span>' % H.escape(c) for c in
                    ['C / Python','STM32 / 裸机','faster-whisper','Playwright','多 Agent 编排','MCP','SQLite / Flask','Remotion'])
    html = '''%s
%s
<header class="hero">
  <img class="hero-buddy" src="assets/img/pip-fly.gif" alt="像素小鸟投递求职信" aria-hidden="true">
  <span class="hero-kicker"><span class="dot"></span>BUILD IN PUBLIC · 2026</span>
  <h1 class="hero-title">把项目<span class="grad">真正跑起来</span>，<br>而不只是停在 demo。</h1>
  <p class="hero-desc">我是<strong>邢宇</strong>，电子信息工程在读。这里记录几个我最想讲清楚的项目——从示波器上抓到的地弹，到 LLM 打分的虚高，每一个结论都有<strong>可复现的证据</strong>和可运行的代码。</p>
  <div class="hero-actions">
    <a class="btn btn-primary" href="#posts">浏览全部文章 →</a>
    <a class="btn btn-ghost" href="%s" target="_blank" rel="noopener">看配套代码 ↗</a>
  </div>
  <div class="hero-stats">%s</div>
</header>

<section class="section" id="about">
  <div class="section-head reveal"><h2>关于我</h2><span class="line"></span></div>
  <div class="about reveal">
    <p>本科在读，做的是<strong>嵌入式 + AI Agent 工程化</strong>这两条线的交叉：硬件侧能自己画板、写裸机、用示波器把「偶发」变成可复现的波形证据；软件侧把抓取、转写、打分、发布做成一条条无人值守的流水线。我关心的不是「能不能跑通」，而是<strong>怎么让结果可核验</strong>——所以这里的每篇文章都尽量给出真实数字和踩坑过程。</p>
    <div class="stack">%s</div>
  </div>
</section>

<section class="section" id="posts">
  <div class="section-head reveal"><h2>项目笔记 <span class="section-count">%d</span></h2><span class="line"></span></div>
  <div class="filters reveal" id="filters">%s</div>
  <div class="grid" id="grid">
%s
  </div>
</section>
%s
<script src="assets/app.js"></script>
</body>
</html>
''' % (head(SITE['title'], SITE['desc'], ''), nav(''), SITE['github'], stats, chips,
       len(POSTS), filters, '\n'.join(cards), footer(''))
    w('index.html', html)
    print('OK index.html (%d cards)' % len(POSTS))


# =============================================================================
# 4) 文章页
# =============================================================================
def build_posts():
    for p in POSTS:
        body_path = os.path.join(ROOT, 'data', 'posts', p['id'] + '.html')
        body = io.open(body_path, encoding='utf-8').read()
        # 章节编号：正文里 h2 可能已带 num span，统一重排
        idx = [0]
        def h2r(m):
            idx[0] += 1
            return '<h2 id="s%d"><span class="num">%02d</span>%s</h2>' % (idx[0], idx[0], m.group(1))
        body = re.sub(r'<h2[^>]*>(?:<span class="num">\d+</span>)?(.*?)</h2>', h2r, body, flags=re.S)
        # 头图插到 meta 之后
        m = re.search(r'(<div class="meta">.*?</div>)', body, flags=re.S)
        hero = '<img class="article-hero reveal" src="../assets/img/%s" alt="%s 配图" loading="lazy">' % (p['img'], H.escape(p['title']))
        if m:
            body = body[:m.end()] + '\n  ' + hero + body[m.end():]
        # 目录（从数据的 sections 生成，与正文 h2 顺序一致）
        toc = ''.join('<a href="#s%d">%02d %s</a>' % (i, i, H.escape(t)) for i, t in enumerate(p['sections'], 1))
        article = '''<div class="article-wrap">
<article class="article" style="--card-accent:__ACCENT__">

  <div class="breadcrumb"><a href="../index.html">首页</a> / 项目笔记 / __TAG__</div>
__BODY__
  <div class="article-end"><a class="back" href="../index.html">← 返回全部文章</a></div>
</article>
<aside class="toc"><div class="toc-box">
  <div class="toc-title">本文目录</div>
__TOC__
</div></aside>
</div>
'''.replace('__ACCENT__', p['art']['main']).replace('__TAG__', H.escape(p['tag'])).replace('__BODY__', body).replace('__TOC__', toc)
        page = '''%s
%s
%s
%s
<script src="../assets/app.js"></script>
</body>
</html>
''' % (head(p['title'], p['desc'] if 'desc' in p else SITE['desc'], '../'), nav('../'), article, footer('../'))
        w('posts/%s.html' % p['id'], page)
    print('OK posts/ (%d articles)' % len(POSTS))


# =============================================================================
# 5) 共享交互脚本
# =============================================================================
APP_JS = r'''/* 全站共享交互 · 由 build.py 输出，勿手动改 */
(function(){
  // 主题切换（含按钮图标反馈）
  var tb=document.getElementById('themeBtn');
  if(tb) tb.addEventListener('click',function(){
    var cur=document.documentElement.dataset.theme==='dark'?'light':'dark';
    document.documentElement.dataset.theme=cur;
    try{localStorage.setItem('xy-theme',cur)}catch(e){}
    tb.textContent=cur==='dark'?'☀':'◐';
  });
  try{if(document.documentElement.dataset.theme==='dark'&&tb)tb.textContent='☀'}catch(e){}

  // 阅读进度
  var pg=document.getElementById('progress');
  window.addEventListener('scroll',function(){
    var h=document.documentElement.scrollHeight-window.innerHeight;
    if(pg) pg.style.width=(h>0?window.scrollY/h*100:0)+'%';
  },{passive:true});

  // 分类筛选（首页）
  var btns=document.querySelectorAll('#filters .filter-btn');
  var cards=document.querySelectorAll('#grid .card');
  btns.forEach(function(b){b.addEventListener('click',function(){
    btns.forEach(function(x){x.classList.remove('active')});b.classList.add('active');
    var f=b.dataset.filter,n=0;
    cards.forEach(function(c){
      var show=(f==='all'||c.dataset.cat===f);
      c.hidden=!show;if(show)n++;
      if(show){c.classList.remove('in');void c.offsetWidth;c.classList.add('in')}
    });
  })});

  // 进场动画（错峰）
  var io=new IntersectionObserver(function(es){
    es.forEach(function(e){
      if(e.isIntersecting){
        var el=e.target, d=el.dataset.delay||'0';
        el.style.transitionDelay=d+'ms';
        el.classList.add('in');io.unobserve(el);
      }
    });
  },{threshold:.06,rootMargin:'0px 0px -30px 0px'});
  document.querySelectorAll('.reveal').forEach(function(el,i){
    if(el.classList.contains('card')) el.dataset.delay=String((i%2)*70);
    io.observe(el);
  });

  // 数字滚动
  function animate(el){
    var raw=el.dataset.num||el.textContent.trim(), m=String(raw).match(/^(\d+)(.*)$/);
    if(!m)return;var t=+m[1],sfx=m[2],st=null,dur=1100;
    var plus=el.querySelector('.plus');if(plus)sfx='';
    function step(ts){if(!st)st=ts;var k=Math.min((ts-st)/dur,1),e=1-Math.pow(1-k,3);
      el.childNodes[0].nodeValue=String(Math.round(t*e));if(k<1)requestAnimationFrame(step);else if(plus)plus.style.opacity=1;}
    requestAnimationFrame(step);
  }
  var no=new IntersectionObserver(function(es){es.forEach(function(e){
    if(e.isIntersecting){animate(e.target);no.unobserve(e.target)}
  })},{threshold:.5});
  document.querySelectorAll('.stat-num').forEach(function(el){no.observe(el)});

  // 卡片光晕跟随鼠标
  document.querySelectorAll('.card').forEach(function(card){
    card.addEventListener('mousemove',function(e){
      var r=card.getBoundingClientRect();
      card.style.setProperty('--mx',(e.clientX-r.left)+'px');
      card.style.setProperty('--my',(e.clientY-r.top)+'px');
    });
  });

  // 目录当前章节高亮
  var links=[].slice.call(document.querySelectorAll('.toc a'));
  if(links.length){
    var heads=[].slice.call(document.querySelectorAll('.article h2[id]'));
    var ho=new IntersectionObserver(function(es){es.forEach(function(e){
      if(e.isIntersecting){var id=e.target.id;
        links.forEach(function(a){a.classList.toggle('active',a.getAttribute('href')==='#'+id)});
      }
    })},{rootMargin:'-80px 0px -70% 0px'});
    heads.forEach(function(h){ho.observe(h)});
  }
})();
'''


def main():
    # 校验数据
    assert len(POSTS) > 0, 'projects.json 无项目'
    for p in POSTS:
        bp = os.path.join(ROOT, 'data', 'posts', p['id'] + '.html')
        assert os.path.exists(bp), '缺少正文: data/posts/%s.html' % p['id']
        assert p['art']['kind'] in ART, '未知配图类型: %s' % p['art']['kind']
    # 生成
    for p in POSTS:
        w('assets/img/%s' % p['img'], build_art(p))
    print('OK assets/img/ (%d arts)' % len(POSTS))
    build_posts()
    build_index()
    w('assets/app.js', APP_JS)
    print('OK assets/app.js')
    print('\n构建完成：%d 项目 / %d 文章 / %d 配图' % (len(POSTS), len(POSTS), len(POSTS)))


if __name__ == '__main__':
    main()
