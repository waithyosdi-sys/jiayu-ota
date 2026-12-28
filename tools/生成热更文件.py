#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
《嘉隅实验高中 · 黎昭昭》10秒生成 GitHub 热更新文件小工具
用法：
1. 把你在酒馆里改好导出的最新角色卡（.png 或 .json 都支持！）放到本脚本同目录或直接拖到本脚本上运行：
   python 生成热更文件.py 你的最新角色卡.png
2. 脚本会自动提取卡内版本号、生成压缩好的 `card_latest.json` 并更新 `manifest.json`。
3. 把生成的 `card_latest.json` 和 `manifest.json` 拖进 GitHub `waithyosdi-sys/jiayu-ota` 仓库点 Commit，全网玩家即可收到热更提示！
"""
import base64, datetime, json, os, struct, sys

def extract_card_json(path):
    if path.lower().endswith('.json'):
        return json.load(open(path, 'r', encoding='utf-8'))
    raw = open(path, 'rb').read()
    assert raw[:8] == b'\x89PNG\r\n\x1a\n', '不是有效的 PNG 或 JSON 文件'
    pos = 8
    while pos < len(raw):
        length = struct.unpack('>I', raw[pos:pos+4])[0]
        ctype = raw[pos+4:pos+8]
        cdata = raw[pos+8:pos+8+length]
        pos += 12 + length
        if ctype == b'tEXt' and cdata.startswith(b'chara\x00'):
            return json.loads(base64.b64decode(cdata[6:]).decode('utf-8'))
    raise RuntimeError('PNG 中未找到 chara 角色卡数据块')

def main():
    card_file = sys.argv[1] if len(sys.argv) > 1 else input('请拖入最新角色卡 (.png 或 .json) 并回车: ').strip().strip('"')
    card = extract_card_json(card_file)
    data = card.get('data', card)
    ver = str(data.get('character_version') or card.get('character_version') or input('请输入新版本号 (如 29.1): ').strip())
    if isinstance(data.get('character_book'), dict) and isinstance(data['character_book'].get('extensions'), dict):
        data['character_book']['extensions']['version'] = ver
    title = input(f'请输入 v{ver} 更新标题 (直接回车使用默认标题): ').strip() or f'v{ver} 版本内容热更新'
    print('请输入本次更新日志（每行一条，输入空行结束）：')
    logs = []
    while True:
        ln = input('> ').strip()
        if not ln:
            break
        logs.append(ln)
    if not logs:
        logs = [f'同步至 v{ver} 最新角色设定、世界书与界面。']

    repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    out_card = os.path.join(repo_root, 'card_latest.json')
    out_mf = os.path.join(repo_root, 'manifest.json')

    with open(out_card, 'wb') as f:
        f.write(json.dumps(card, ensure_ascii=False, separators=(',', ':')).encode('utf-8'))

    mf = {
        'version': ver,
        'date': datetime.date.today().isoformat(),
        'title': title,
        'card_url': 'card_latest.json',
        'changelog': logs,
    }
    with open(out_mf, 'w', encoding='utf-8') as f:
        json.dump(mf, f, ensure_ascii=False, indent=2)

    print(f'\n✅ 已生成：{out_card} 与 {out_mf}')
    print('现在只需把这两个文件上传覆盖到 GitHub 仓库 waithyosdi-sys/jiayu-ota 的根目录并 Commit 即可！')

if __name__ == '__main__':
    main()
