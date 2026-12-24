"""Public launcher and local report renderer. Standard library only."""
import argparse
import json
import os
import shutil
import subprocess
import sys
import webbrowser
from pathlib import Path
from report import export
ROOT = Path(__file__).resolve().parent


def main(argv):
    if not argv or argv[0] in ('demo','buy'):
        page=ROOT/('index.html' if argv and argv[0]=='buy' else 'demo.html')
        print(page)
        webbrowser.open(page.as_uri())
        return 0
    if argv[0]=='render':
        parser=argparse.ArgumentParser()
        parser.add_argument('report',type=Path)
        parser.add_argument('-o','--out',type=Path,required=True)
        args=parser.parse_args(argv[1:])
        if args.report.stat().st_size>100*1024**2:
            sys.exit('报告过大。')
        data=json.loads(args.report.read_text(encoding='utf8'))
        if not isinstance(data,list) or not data:
            sys.exit('缺少报告记录。')
        for r in data:
            if not isinstance(r,dict) or not {'rows','notes','file','kind','sha256'}<=r.keys() or not all(
                    isinstance(row,list) and len(row)==4 and all(isinstance(x,str) for x in row) for row in r['rows']):
                sys.exit('报告格式错误。')
        print(export(data,args.out))
        return 0
    exe=os.getenv('TRACELOOM_BIN') or shutil.which('TraceLoom.exe' if os.name=='nt' else 'TraceLoom')
    if not exe or Path(exe).resolve()==Path(__file__).resolve():
        sys.exit('未找到 Pro 客户端。请设置 TRACELOOM_BIN，或运行 python traceloom.py demo 试阅。')
    return subprocess.call([exe,*argv])


if __name__=='__main__':
    sys.exit(main(sys.argv[1:]))
