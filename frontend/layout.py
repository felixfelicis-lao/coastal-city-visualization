"""全局布局与样式，不处理天气数据。"""
import streamlit as st
from config.settings import ROOT, APP_TITLE
from frontend.i18n import install_chinese_widgets

def setup_page():
    st.set_page_config(page_title=APP_TITLE, page_icon="🌊", layout="wide")
    st.set_option("client.toolbarMode", "minimal")
    install_chinese_widgets()
    css=(ROOT/'frontend'/'styles'/'dark.css').read_text(encoding='utf-8')
    st.markdown(f'<style>{css}</style>',unsafe_allow_html=True)

def render_navigation():
    if 'active_section' not in st.session_state:
        st.session_state.active_section='天气与气候'
    def select_section(section):
        st.session_state.active_section=section
    with st.sidebar:
        st.markdown('<div class="sidebar-brand"><div class="sidebar-brand-icon">◈</div><div class="sidebar-brand-title">滨海城市研究室</div><div class="sidebar-brand-sub">滨海度假城市数据分析</div></div>',unsafe_allow_html=True)
        st.markdown('<div class="sidebar-nav-label">探索与分析</div>',unsafe_allow_html=True)
        with st.container(key='side_navigation'):
            for name,icon in [('天气与气候','☀️'),('交通与可达性','🧭')]:
                st.button(name,icon=icon,key='nav_'+name,width='stretch',
                    type='primary' if st.session_state.active_section==name else 'secondary',
                    on_click=select_section,args=(name,))
        st.divider()
    return st.session_state.active_section

def render_header(year, start, end):
    st.markdown('<div class="eyebrow">天气与气候 / 数据观测台</div>',unsafe_allow_html=True)
    st.markdown('<div class="hero-title">沿着海岸，读懂四季</div>',unsafe_allow_html=True)
    st.markdown(f'<div class="hero-sub">{year} 年滨海城市气温与降水分析 · {start}—{end} 月</div>',unsafe_allow_html=True)
