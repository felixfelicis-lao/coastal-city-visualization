"""应用入口：公共界面初始化与板块路由，不写业务计算。"""
from frontend.layout import setup_page, render_navigation
from modules.weather.page import render as render_weather
from modules.traffic.page import render as render_traffic

def main():
    setup_page()
    section = render_navigation()
    if section == '天气与气候':
        render_weather()
    elif section == "交通与可达性":
        render_traffic()

if __name__ == '__main__':
    main()
