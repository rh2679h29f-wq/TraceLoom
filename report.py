from pathlib import Path
from collections import Counter
import json


def delta(a,b):
    old,new = (Counter(map(tuple,x["rows"])) for x in (a,b))
    diff = [[s+" · "+k, obj,f,v] for s,items in [("新增",new-old),("移除",old-new)]
            for k,obj,f,v in items.elements()]
    return dict(file=a['file']+" → "+b['file'],kind="DIFF",sha256=b["sha256"],
                rows=diff,notes=["比较静态结构记录。修改显示为移除和新增，文件内容仍可能有其他变化。"])


def export(reports,folder):
    folder.mkdir(parents=True, exist_ok=False)
    data=json.dumps(reports,ensure_ascii=False,indent=2)
    (folder/'report.json').write_text(data,encoding='utf8')
    html=Path(__file__).with_name('report.html').read_text(encoding='utf8')
    (folder/'index.html').write_text(html.replace('@@DATA@@',data.replace('<', r'\u003c')),encoding='utf8')
    return folder/'index.html'
