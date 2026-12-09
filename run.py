"""在 PyCharm 中右键运行本文件即可启动页面。"""
from pathlib import Path
import os
import subprocess
import sys

if __name__ == '__main__':
    root = Path(__file__).resolve().parent
    os.chdir(root)
    try:
        import streamlit
    except ImportError:
        print('请先在当前 Python 环境安装依赖：')
        print(f'"{sys.executable}" -m pip install -r requirements.txt')
        raise SystemExit(1)
    command=[sys.executable,'-m','streamlit','run',str(root/'app.py'),
             '--server.address=127.0.0.1','--server.port=8601',
             '--server.headless=false','--browser.gatherUsageStats=false']
    process=subprocess.Popen(command,cwd=root)
    try:
        raise SystemExit(process.wait())
    except KeyboardInterrupt:
        process.terminate()
        process.wait(timeout=10)
