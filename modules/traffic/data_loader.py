"""本地地图与城市目录读取，不请求在线服务。"""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parent/'assets'

def load_map():
    return json.loads((ROOT/'china_provinces.geojson').read_text(encoding='utf-8'))

def load_cities():
    return json.loads((ROOT/'cities.json').read_text(encoding='utf-8'))
