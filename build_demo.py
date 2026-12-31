"""Generate a standalone offline report from the two synthetic fixtures."""
from pathlib import Path
from html import escape
from skin_audit import audit, load

root = Path(__file__).resolve().parent
labels={'OUTSIDE_REGION':'区域外骨骼','OVER_LIMIT':'影响数超限','WEIGHT_SUM':'总和异常','NO_ACTIVE_WEIGHT':'没有有效影响'}
def panel(name,mode,heading,explanation):
    data=load(root/f'samples/{name}.json')
    if mode=='tight':
        data['allowed'].remove('twist_R')
    result=audit(data)
    vs={v['id']:v['weights'] for v in data['vertices']}
    body=[]
    for item in result['rows']:
        i=item['id']
        bars=''
        values=''
        for bone,w in vs[i].items():
            tint='warn' if bone in item['outside'] else ('help' if bone=='twist_R' else '')
            bars+=f'<i class="{tint}" style="width:{100*w:.5f}%"></i>'
            values+=f'<span class="{tint}">{escape(bone)} {w:.0%}</span>'
        flags=' · '.join(labels[c] for c in item['codes']) or '通过'
        c='bad' if item['codes'] else 'ok'
        extra=' · '.join(map(escape,item['outside']))
        if extra:
            flags+=' · '+extra
        body.append(f'<article><div><b>vtx[{i}]</b> <small>{item["active"]} 个影响 / 总和 {item["total"]:.3f}</small></div><strong class="{c}">{flags}</strong><div class="bar">{bars}</div><div class="values">{values}</div></article>')
    return f'<section class="{mode}"><h2>{escape(heading)}</h2><div class="counter">{result["flagged"]} / {result["checked"]} 个顶点待复核</div><p>{escape(explanation)}</p>{"".join(body)}</section>'
panels=[
 panel('before','before','总和为 1，为什么还要检查？','12 号顶点受左脚 foot_L 影响。15 号使用了第五根骨骼，超过样例上限。13 号的手腕辅助骨 twist_R 在允许名单中，应保留。'),
 panel('after','after','修改后，辅助权重仍保留','本页读取另一份手工构造的对照数据。12 号的左脚权重移至手掌，15 号的拇指权重移至手掌。只说明数字通过规则检查，实际动作仍须回看。'),
 panel('before','tight','去掉辅助骨会怎样？','使用原始权重，仅把 twist_R 从允许名单移除。13 号也被标记，15 号同时触发两条规则。检查结果依赖设置，不能直接批量清除。')]
head="""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Skin Audit · 蒙皮权重检查</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f4f7f6;color:#163637;font:16px/1.65 system-ui,sans-serif}
main{width:min(94%,830px);margin:22px auto;padding:clamp(12px,4vw,40px);background:white;border-top:5px solid #137064}
header,footer,small{font-size:13px;color:#496260}header{font-weight:700;letter-spacing:.09em}h1{margin:14px 0 3px;font-size:clamp(25px,4vw,34px)}p{margin:8px 0 19px}
label{display:inline-block;font-weight:600;background:#edf3f1;border:1px solid #b7d3cd;cursor:pointer;padding:9px 12px;border-radius:4px;margin:2px 3px 2px 0;font-size:14px}
input{position:absolute;opacity:0;width:1px;height:1px}input:focus-visible+label{outline:3px solid #ca8214}
input:checked+label{background:#0f6157;color:white;border-color:#0f6157}
section{display:none;margin-top:22px}#a:checked~.before,#b:checked~.after,#c:checked~.tight{display:block}
.counter{font-weight:bold;color:#165e52}h2{font-size:21px;margin-bottom:5px}
article{padding:12px 0 13px;border-top:1px solid #cddad6;display:flex;flex-wrap:wrap;gap:4px 16px;align-items:baseline;justify-content:space-between}
b{font-family:monospace;font-size:16px;margin-right:6px}strong{font-size:14px}.bad,.values .warn{color:#ad3a14}.ok{color:#11695a}.values .help{color:#425c9c}
.bar{flex-basis:100%;display:flex;gap:0;margin:6px 0 2px;height:9px;background:#eef3f1}.bar i{background:#11736a;box-shadow:inset 1px 0 white}
.bar i:nth-child(2n){background:#62ac9a}.bar i.warn{background:#c95321}.bar i.help{background:#536fb8}.values{display:flex;gap:3px 15px;flex-wrap:wrap;font:13px/1.6 monospace}
footer{margin-top:16px;padding-top:16px;border-top:1px solid #acc4bd}
</style><main><header>SKIN AUDIT　 /　 个人复现 · 合成数据</header>
<h1>右手区域的蒙皮权重检查</h1>
<p>本例最多允许 4 个有效影响。权重大于 0.00001 时才计入个数。点击下方选项对照检查结果。</p>
<input type="radio" id="a" name="state" checked><label for="a">原始样例</label>
<input type="radio" id="b" name="state"><label for="b">调整后</label>
<input type="radio" id="c" name="state"><label for="c">移除辅助骨许可</label>
"""
tail="""<footer>只读检查 · 本页由 Python 从两份合成样例生成，全部结果已预计算。未连接 Maya，不修改权重。Maya 读取适配器尚待实际场景验证。</footer></main></html>"""
(root/'demo.html').write_text(head+''.join(panels)+tail,encoding='utf-8')
