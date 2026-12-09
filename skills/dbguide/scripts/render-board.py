#!/usr/bin/env python3
"""dbguide 从 JSON 结构清单生成可离线打开的数据库导读。
在技能目录 skills/dbguide 下运行 python3 scripts/render-board.py examples/library.json --output my-board.html
默认读取包内 assets/table-board-template.html，也可以用 --template 指定另一个模板。

tables[].name 是全图唯一 ID。同名表请用库/模式限定该 ID，qualifiedName 用于展示。
fields 列出 name、type，pk/required 可选。表的 scopeLabel、group、purpose、grain、
tip、rowCount、rowCountAsOf、keys 及字段的 dbComment、枚举等均可省略。
edges 由引用方 from 指向目标 to，cols 与 refs 逐列对应。kind 可选 fk、logical
（跨库逻辑引用）、documented（同库设计引用）、planned（设计中待建）。
guides 可省略；每个步骤的 edge 是 edges 从 0 开始的位置，可沿任一方向阅读。
输入是结构清单和可选的业务说明；生成时不连接数据库。现有输出用 --force 覆盖。
"""
import argparse
from collections import Counter, defaultdict
import json
import math
import os
from pathlib import Path
import re
import sys
import tempfile
import xml.etree.ElementTree as ET

def check(condition, message):
    if not condition:
        raise ValueError(message)

def embed(html, name, value):
    pattern = r'(<script id="' + name + r'" type="application/json">).*?(</script>)'
    blob = json.dumps(value, ensure_ascii=False, separators=(',', ':'), allow_nan=False).replace('<','\\u003c')
    result, count = re.subn(pattern, lambda match: match[1] + blob + match[2], html, flags=re.S)
    check(count == 1, f'模板缺少唯一的数据块 {name}')
    return result

ISLAND_GAP = 174
GOLDEN_ANGLE = math.pi * (3 - math.sqrt(5))
LABEL_HALF_WIDTH = 90


def constellation(names, neighbors):
    """Seed from the busiest table, relax the local graph, then separate label boxes."""
    local = {name: sorted(peer for peer in neighbors[name] if peer in names) for name in names}
    ranked = sorted(names, key=lambda n: (-len(local[n]), -len(neighbors[n]), n))
    order, seen = [], set()
    for hub in ranked:
        if hub in seen:
            continue
        component = [hub]
        seen.add(hub)
        for name in component:
            for peer in sorted(local[name], key=lambda n: (-len(local[n]), n)):
                if peer not in seen:
                    component.append(peer)
                    seen.add(peer)
        order.extend(component)

    seed = [(math.sqrt(i) * math.cos(i * GOLDEN_ANGLE),
             math.sqrt(i) * math.sin(i * GOLDEN_ANGLE)) for i in range(len(order))]
    points = seed[:]
    pairs = {tuple(sorted((name, peer))) for name in order for peer in local[name]}
    # Repel every pair and add attraction only for direct intra-island relations.
    for tick in range(72):
        forces = [[-x * .80 + (sx - x) * .035, -y * .80 + (sy - y) * .035]
                  for (x, y), (sx, sy) in zip(points, seed)]
        forces[0][0] -= points[0][0] * .85
        forces[0][1] -= points[0][1] * .85
        for i, a in enumerate(order):
            x, y = points[i]
            for j in range(i + 1, len(order)):
                u, v = points[j]
                dx, dy = x - u, y - v
                distance = max(.03, math.hypot(dx, dy))
                force = .72 / distance
                if tuple(sorted((a, order[j]))) in pairs:
                    force -= .31 * distance ** 2
                fx, fy = dx * force / distance, dy * force / distance
                forces[i][0] += fx
                forces[i][1] += fy
                forces[j][0] -= fx
                forces[j][1] -= fy
        temperature = .24 * (1 - tick / 72)
        for i, ((x, y), (fx, fy)) in enumerate(zip(points, forces)):
            step = min(1, temperature / max(.001, math.hypot(fx, fy)))
            points[i] = x + fx * step, y + fy * step

    top, bottom = {}, {}
    for name in order:
        degree = len(neighbors[name])
        radius = 10 if degree < 3 else 13 if degree < 6 else 17 if degree < 10 else 22
        top[name], bottom[name] = radius + 6, radius + 79

    # Test the whole node and two-line label envelope. Search radially around
    # each relaxed point so collision removal cannot snap back to a grid.
    positions = {}
    for name, (px, py) in zip(order, points):
        px, py = px * 116, py * 97
        i = 0
        while True:
            step, angle = 17 * math.sqrt(i), i * GOLDEN_ANGLE
            x = round(px + step * math.cos(angle), 2)
            y = round(py + step * math.sin(angle), 2)
            if all(abs(x - u) >= 2 * LABEL_HALF_WIDTH + 8 or
                   abs(y - v) >= max(95, (bottom[peer] + top[name] if y > v
                                        else bottom[name] + top[peer]) + 8)
                   for peer, (u, v) in positions.items()):
                positions[name] = x, y
                break
            i += 1

    left = min(x for x, _ in positions.values()) - LABEL_HALF_WIDTH - 18
    right = max(x for x, _ in positions.values()) + LABEL_HALF_WIDTH + 18
    upper = min(y - top[n] for n, (_, y) in positions.items()) - 44
    lower = max(y + bottom[n] for n, (_, y) in positions.items()) + 18
    width, height = math.ceil(right - left), math.ceil(lower - upper)
    return width, height, {n: (x - left, y - upper) for n, (x, y) in positions.items()}


def arrange(tables, edges):
    """Pack padded domain bounds with corridors and favor short cross-domain links."""
    members = defaultdict(set)
    group_of = {}
    neighbors = defaultdict(set)
    links = defaultdict(Counter)
    for table in tables:
        name, group = table['name'], table['group']
        members[group].add(name)
        group_of[name] = group
    if not members:
        return dict(width=690, height=470, pos={}, zones=[])
    for edge in edges:
        a, b = edge['from'], edge['to']
        if a == b:
            continue
        neighbors[a].add(b)
        neighbors[b].add(a)
        ga, gb = group_of[a], group_of[b]
        if ga != gb:
            links[ga][gb] += 1
            links[gb][ga] += 1

    groups = sorted(members, key=lambda g: (-len(members[g]), g))
    islands = {g: constellation(members[g], neighbors) for g in groups}
    cross_group = [(a, b, weight) for a in groups for b, weight in sorted(links[a].items()) if a < b]
    total_weight = max(1, sum(weight for _, _, weight in cross_group))
    target_ratio = 1.5
    island_area = sum(w * h for w, h, _ in islands.values())

    def pack(order, lengths):
        rows, offset = [], 0
        for length in lengths:
            row = order[offset:offset + length]
            row_width = sum(islands[g][0] for g in row) + (length - 1) * ISLAND_GAP
            row_height = max(islands[g][1] for g in row)
            rows.append((row, row_width, row_height))
            offset += length
        packed_width = max(row_width for _, row_width, _ in rows)
        boxes = {}
        y = 0
        for row, row_width, row_height in rows:
            x = (packed_width - row_width) / 2
            for g in row:
                w, h, _ = islands[g]
                boxes[g] = (x, y + (row_height - h) / 2, w, h)
                x += w + ISLAND_GAP
            y += row_height + ISLAND_GAP
        return boxes, packed_width, y - ISLAND_GAP

    def score(order, lengths):
        boxes, w, h = pack(order, lengths)
        balance = math.log((w / h) / target_ratio) ** 2
        travel = 0
        for a, b, weight in cross_group:
            x, y, aw, ah = boxes[a]
            u, v, bw, bh = boxes[b]
            travel += weight * math.hypot(x + aw / 2 - u - bw / 2, y + ah / 2 - v - bh / 2)
        return 2.4 * balance + .28 * w * h / island_area + .60 * travel / (total_weight * math.hypot(w, h))

    connected = [groups[0]]
    remaining = set(groups[1:])
    while remaining:
        g = min(remaining, key=lambda g: (-sum(links[g][p] for p in connected), -len(members[g]), g))
        connected.append(g)
        remaining.remove(g)
    best = None
    ideal_rows = max(1, round(math.sqrt(len(groups) / target_ratio)))
    for row_count in range(max(1, ideal_rows - 1), min(len(groups), ideal_rows + 2) + 1):
        lengths = [len(groups) // row_count + (i < len(groups) % row_count)
                   for i in range(row_count)]
        variants = [lengths]
        if row_count >= 2 and lengths[-1] > 1:
            variants.append([lengths[0]+1,*lengths[1:-1],lengths[-1]-1])
        for lengths in variants:
            for initial in (groups, connected):
                order = initial[:]
                current = score(order, lengths)
                for _ in range(7):
                    improved = False
                    for i in range(len(order)):
                        for j in range(i + 1, min(len(order), i + 25)):
                            order[i], order[j] = order[j], order[i]
                            value = score(order, lengths)
                            if value < current - 1e-9:
                                current, improved = value, True
                            else:
                                order[i], order[j] = order[j], order[i]
                    if not improved:
                        break
                if best is None or current < best[0]:
                    best = current, order, lengths

    _, order, lengths = best
    boxes, packed_width, packed_height = pack(order, lengths)
    margin = 22
    zones, positions = [], {}
    for group in order:
        x, y, w, h = boxes[group]
        x, y = x + margin, y + margin
        zones.append(dict(group=group, x=x, y=y, w=w, h=h, count=len(members[group])))
        for name, (px, py) in islands[group][2].items():
            positions[name] = [round(x + px, 2), round(y + py, 2)]
    return dict(width=packed_width + 2 * margin, height=packed_height + 2 * margin,
                pos=positions, zones=zones)

SVG_NAMESPACE = 'http://www.w3.org/2000/svg'


def brand_metadata(raw):
    meta = dict(raw)
    badge = meta.pop('badgeText', None)
    if isinstance(badge, str) and 0 < len(badge.strip()) <= 4:
        meta['badgeText'] = badge.strip()
    logo = meta.pop('brandLogoSvg', None)
    if not isinstance(logo, str) or re.search(r'<!\s*(?:DOCTYPE|ENTITY)\b', logo, re.I):
        return meta
    try:
        svg = ET.fromstring(logo)
    except (ET.ParseError, ValueError):
        return meta
    if svg.tag == 'svg':
        svg.set('xmlns', SVG_NAMESPACE)
        logo = ET.tostring(svg, encoding='unicode')
    elif svg.tag != '{' + SVG_NAMESPACE + '}svg':
        return meta
    meta['brandLogoSvg'] = logo
    return meta


def render(html, spec, relayout=False):
    meta = spec.get('meta', {})
    check(isinstance(meta, dict), 'meta 应为对象')
    meta = brand_metadata(meta)
    locations = meta.get('locations', [])
    check(isinstance(locations,list) and all(isinstance(v,str) for v in locations), 'meta.locations 应为名称列表')
    tables, metadata, narratives, columns = [], {}, {}, {}
    check(isinstance(spec.get('tables'), list), 'tables 应为数组')
    for raw in spec['tables']:
        name = raw['name']
        check(isinstance(name,str) and name.strip() and name not in columns, f'表 ID 重复或为空：{name!r}')
        fields = raw.get('fields', [])
        check(isinstance(fields,list), f'{name}.fields 应为数组')
        column_names = [f['name'] for f in fields]
        check(all(isinstance(n,str) and n for n in column_names) and len(column_names)==len(set(column_names)), f'{name} 的字段名重复或为空')
        columns[name] = set(column_names)
        t = dict(name=name,title=raw.get('title') or name,group=raw.get('group') or '未分组',
                 purpose=raw.get('purpose',''),about=raw.get('about',''),scopeLabel=raw.get('scopeLabel',''),
                 qualifiedName=raw.get('qualifiedName') or name,source=raw.get('source',''),
                 planned=bool(raw.get('planned',False)),fields=fields)
        tables.append(t)
        m = {k:raw[k] for k in ('rowCount','rowCountAsOf','rowCountSource','keys','dbComment','dbCommentSource') if k in raw}
        if m.get('rowCount') is not None:
            check(type(m['rowCount']) is int and m['rowCount']>=0,f'{name}.rowCount 应为非负整数或 null')
        m['fields'] = {f['name']:f for f in fields}
        metadata[name] = m
        narratives[name] = {k:raw.get(k,'') for k in ('grain','question','tip')}
        narratives[name]['source'] = raw.get('narrativeSource', raw.get('source',''))
    edges = []
    for i, edge in enumerate(spec.get('edges', [])):
        a, b = edge['from'], edge['to']
        check(a in columns and b in columns, f'关系 {i} 引用了不存在的表')
        kind = edge.get('kind','fk')
        check(kind in ('fk','logical','documented','planned'),f'关系 {i} 的 kind 无效')
        cols, refs = edge['cols'], edge['refs']
        check(isinstance(cols,list) and isinstance(refs,list) and len(cols)==len(refs)>0, f'关系 {i} 的两端字段必须一一对应')
        check(set(cols)<=columns[a] and set(refs)<=columns[b], f'关系 {i} 引用了未声明的字段')
        edges.append(dict(edge,id=i,kind=kind))
    guides = spec.get('guides',[])
    ids = set()
    for guide in guides:
        steps = guide['steps']
        check(isinstance(guide['id'],str) and guide['id'] and guide['id'] not in ids,'导读 ID 重复或为空')
        ids.add(guide['id'])
        check(isinstance(guide.get('title'),str) and guide['title'] and steps, f'{guide["id"]} 缺少标题或步骤')
        for i, step in enumerate(steps):
            check(step['table'] in columns, f'导读 {guide["id"]} 第 {i+1} 步引用了未知表')
            edge_id = step.get('edge')
            if edge_id is None: continue
            check(i>0 and type(edge_id) is int and 0<=edge_id<len(edges),f'第 {i+1} 步的关系编号无效')
            e = edges[edge_id]
            check({step['table'],steps[i-1]['table']}=={e['from'],e['to']},f'第 {i+1} 步的关系与两端不符')
    layout = spec.get('layout')
    if layout is None or relayout: layout = arrange(tables, edges)
    else:
        check(set(layout['pos'])==set(columns) and all(len(p)==2 and all(math.isfinite(v) for v in p) for p in layout['pos'].values()),'layout.pos 应包含每张表的有限坐标对')
        check(all(math.isfinite(layout[k]) and layout[k]>0 for k in ('width','height')),'布局宽高必须为正数')
    title = next((value.strip() for value in (spec.get('title'), meta.get('name'))
                  if isinstance(value, str) and value.strip()), '数据库关系网')
    data = dict(meta=meta,tables=tables,edges=edges,layout=layout,title=title,source=spec.get('source',''),scope=spec.get('scope',''))
    content = {'data':data,'field-metadata':{'tables':metadata},'business-guides':{'tables':narratives,'guides':guides},
               'glossary':dict({'fields':{},'values':{}}, **spec.get('glossary',{})),'evidence':spec.get('evidence',{})}
    for key, value in content.items(): html=embed(html,key,value)
    return html

def main():
    p=argparse.ArgumentParser(description='dbguide · 从 JSON 生成离线数据库导读')
    p.add_argument('input',type=Path,help='数据库结构 JSON')
    p.add_argument('--template',type=Path,default=Path(__file__).resolve().parents[1] / 'assets' / 'table-board-template.html')
    p.add_argument('--output','-o',type=Path,required=True)
    p.add_argument('--force',action='store_true',help='覆盖已存在的输出文件')
    p.add_argument('--relayout',action='store_true',help='忽略输入坐标，重新计算业务分区布局')
    args=p.parse_args()
    tmp=None
    try:
        check(args.output.resolve() != args.input.resolve(),'输出文件不能覆盖输入 JSON')
        check(args.output.resolve() != args.template.resolve() or args.force,'用 --force 才能原子更新内嵌示例的模板')
        html=render(args.template.read_text(encoding='utf-8'),json.loads(args.input.read_text(encoding='utf-8')), relayout=args.relayout)
        with tempfile.NamedTemporaryFile('w',encoding='utf-8',dir=args.output.parent,delete=False) as out:
            tmp=Path(out.name)
            out.write(html)
        os.chmod(tmp, 0o644)
        if args.force: os.replace(tmp,args.output)
        else: os.link(tmp,args.output)
    except (ValueError,OSError,KeyError,TypeError) as exc:
        sys.exit(f'生成失败：{exc}')
    finally:
        if tmp and tmp.exists(): tmp.unlink()
    print(args.output)

if __name__=='__main__': main()
