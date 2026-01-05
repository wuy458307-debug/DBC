#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
DBC 文件解析工具 - Web 版本
使用 Streamlit 构建，可部署到 Streamlit Cloud 或 GitHub Pages
"""

import streamlit as st
import pandas as pd
import json
import re
from pathlib import Path
import io

try:
    import cantools
except ImportError:
    st.error("❌ 未安装 cantools 库，请运行: `pip install cantools`")
    st.stop()

# 页面配置
st.set_page_config(
    page_title="DBC 文件解析工具",
    page_icon="📡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义 CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .info-box {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    .success-box {
        background-color: #d4edda;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
        border-left: 4px solid #28a745;
    }
</style>
""", unsafe_allow_html=True)


def fix_dbc_file(content, filename):
    """修复 DBC 文件中的信号定义错误"""
    lines = content.split('\n')
    fixed_lines = []
    i = 0
    fixes_applied = []
    
    while i < len(lines):
        line = lines[i]
        bo_match = re.match(r'BO_ (\d+) (\w+): (\d+) (\w+)', line)
        
        if bo_match:
            msg_id = bo_match.group(1)
            msg_name = bo_match.group(2)
            msg_length = int(bo_match.group(3))
            msg_bits = msg_length * 8
            
            signal_lines = []
            max_sig_end = 0
            problem_signals = []
            
            i += 1
            while i < len(lines) and lines[i].strip().startswith('SG_'):
                sig_line = lines[i]
                signal_lines.append(sig_line)
                
                sig_match = re.match(r'SG_ (\w+) : (\d+)\|(\d+)@', sig_line.strip())
                
                if sig_match:
                    sig_name = sig_match.group(1)
                    sig_start = int(sig_match.group(2))
                    sig_length = int(sig_match.group(3))
                    sig_end = sig_start + sig_length
                    
                    if sig_end > max_sig_end:
                        max_sig_end = sig_end
                    
                    if sig_end > msg_bits:
                        problem_signals.append((sig_name, sig_start, sig_length, sig_end))
                
                i += 1
            
            if max_sig_end > msg_bits:
                required_bytes = (max_sig_end + 7) // 8
                new_line = f'BO_ {msg_id} {msg_name}: {required_bytes} {bo_match.group(4)}'
                fixed_lines.append(new_line)
                
                problem_sig_names = [s[0] for s in problem_signals]
                fixes_applied.append({
                    "消息": msg_name,
                    "ID": msg_id,
                    "原长度": f"{msg_length} 字节",
                    "新长度": f"{required_bytes} 字节",
                    "问题信号": ", ".join(problem_sig_names)
                })
            else:
                fixed_lines.append(line)
            
            fixed_lines.extend(signal_lines)
        else:
            fixed_lines.append(line)
            i += 1
    
    fixed_content = '\n'.join(fixed_lines)
    return fixed_content, fixes_applied


def load_dbc_file(uploaded_file, use_strict=True):
    """加载 DBC 文件"""
    try:
        content = uploaded_file.read()
        # 尝试解码
        try:
            text_content = content.decode('utf-8')
        except:
            text_content = content.decode('gbk', errors='ignore')
        
        # 尝试解析
        try:
            db = cantools.database.load_string(text_content, strict=use_strict)
            return db, text_content, None
        except Exception as e:
            error_msg = str(e)
            # 如果是信号超出范围的错误，尝试修复
            if "does not fit in message" in error_msg or not use_strict:
                if use_strict:
                    # 尝试修复
                    fixed_content, fixes = fix_dbc_file(text_content, uploaded_file.name)
                    try:
                        db = cantools.database.load_string(fixed_content, strict=True)
                        return db, fixed_content, fixes
                    except:
                        pass
                
                # 如果修复失败，尝试宽松模式
                try:
                    db = cantools.database.load_string(text_content, strict=False)
                    return db, text_content, "loose_mode"
                except:
                    pass
            
            return None, text_content, error_msg
    except Exception as e:
        return None, None, str(e)


# 主界面
st.markdown('<div class="main-header">📡 DBC 文件解析工具</div>', unsafe_allow_html=True)
st.markdown("---")

# 侧边栏
with st.sidebar:
    st.header("📤 上传 DBC 文件")
    uploaded_file = st.file_uploader(
        "选择 DBC 文件",
        type=['dbc'],
        help="上传 CAN 总线数据库文件（.dbc）"
    )
    
    if uploaded_file:
        st.success(f"✅ 已上传: {uploaded_file.name}")
        st.info(f"文件大小: {len(uploaded_file.read()) / 1024:.2f} KB")
        uploaded_file.seek(0)  # 重置文件指针

# 主内容区域
if uploaded_file is not None:
    # 加载文件
    if 'db' not in st.session_state or st.session_state.get('current_file') != uploaded_file.name:
        with st.spinner("正在解析 DBC 文件..."):
            db, content, error_or_fixes = load_dbc_file(uploaded_file)
            
            if db is None:
                st.error(f"❌ 解析失败: {error_or_fixes}")
                st.stop()
            
            st.session_state['db'] = db
            st.session_state['content'] = content
            st.session_state['current_file'] = uploaded_file.name
            st.session_state['fixes'] = error_or_fixes if isinstance(error_or_fixes, list) else None
            st.session_state['loose_mode'] = error_or_fixes == "loose_mode"
    
    db = st.session_state['db']
    fixes = st.session_state.get('fixes')
    loose_mode = st.session_state.get('loose_mode', False)
    
    # 显示修复信息
    if fixes:
        st.markdown('<div class="success-box">', unsafe_allow_html=True)
        st.success("✅ 文件已自动修复！")
        st.write("**修复内容:**")
        fixes_df = pd.DataFrame(fixes)
        st.dataframe(fixes_df, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
        # 提供下载修复后的文件
        st.download_button(
            label="📥 下载修复后的文件",
            data=st.session_state['content'],
            file_name=f"{Path(uploaded_file.name).stem}_fixed.dbc",
            mime="text/plain"
        )
    elif loose_mode:
        st.warning("⚠️ 文件包含错误，已使用宽松模式加载。建议修复文件以获得准确结果。")
    
    # 标签页
    tab1, tab2, tab3, tab4, tab5 = st.tabs(["📊 基本信息", "🔗 节点列表", "📨 消息列表", "📡 信号列表", "🔍 消息详情"])
    
    with tab1:
        st.header("基本信息")
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("节点数量", len(db.nodes))
        with col2:
            st.metric("消息数量", len(db.messages))
        with col3:
            signal_count = sum(len(msg.signals) for msg in db.messages)
            st.metric("信号总数", signal_count)
        with col4:
            version = db.version if hasattr(db, 'version') and db.version else "N/A"
            st.metric("版本", version)
        
        st.markdown("---")
        st.subheader("节点列表")
        nodes_df = pd.DataFrame({
            "序号": range(1, len(db.nodes) + 1),
            "节点名称": [node.name for node in db.nodes]
        })
        st.dataframe(nodes_df, use_container_width=True, hide_index=True)
    
    with tab2:
        st.header("节点列表")
        nodes_data = []
        for i, node in enumerate(db.nodes, 1):
            nodes_data.append({
                "序号": i,
                "节点名称": node.name
            })
        st.dataframe(pd.DataFrame(nodes_data), use_container_width=True, hide_index=True)
    
    with tab3:
        st.header("消息列表")
        messages_data = []
        for message in db.messages:
            messages_data.append({
                "ID (十六进制)": f"0x{message.frame_id:03X}",
                "ID (十进制)": message.frame_id,
                "消息名称": message.name,
                "长度 (字节)": message.length,
                "发送节点": ", ".join(message.senders) if message.senders else "N/A",
                "周期 (ms)": message.cycle_time if message.cycle_time else "N/A",
                "信号数": len(message.signals)
            })
        
        messages_df = pd.DataFrame(messages_data)
        st.dataframe(messages_df, use_container_width=True, hide_index=True)
    
    with tab4:
        st.header("信号列表")
        signals_data = []
        for message in db.messages:
            for signal in message.signals:
                signals_data.append({
                    "所属消息": message.name,
                    "信号名称": signal.name,
                    "起始位": signal.start,
                    "长度 (位)": signal.length,
                    "单位": signal.unit if signal.unit else "",
                    "最小值": f"{signal.minimum:.2f}" if signal.minimum is not None else "N/A",
                    "最大值": f"{signal.maximum:.2f}" if signal.maximum is not None else "N/A",
                    "缩放": f"{signal.scale:.4f}" if signal.scale is not None else "N/A",
                    "偏移": f"{signal.offset:.4f}" if signal.offset is not None else "N/A"
                })
        
        signals_df = pd.DataFrame(signals_data)
        st.dataframe(signals_df, use_container_width=True, hide_index=True)
    
    with tab5:
        st.header("消息详情")
        
        # 消息选择
        message_names = [msg.name for msg in db.messages]
        selected_message = st.selectbox("选择消息", message_names)
        
        if selected_message:
            try:
                message = db.get_message_by_name(selected_message)
                
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("消息 ID", f"0x{message.frame_id:03X} ({message.frame_id})")
                    st.metric("长度", f"{message.length} 字节")
                with col2:
                    st.metric("发送节点", ", ".join(message.senders) if message.senders else "N/A")
                    st.metric("周期", f"{message.cycle_time} ms" if message.cycle_time else "N/A")
                
                st.markdown("---")
                st.subheader("信号列表")
                
                if message.signals:
                    signal_details = []
                    for signal in message.signals:
                        signal_details.append({
                            "信号名称": signal.name,
                            "起始位": signal.start,
                            "长度 (位)": signal.length,
                            "单位": signal.unit if signal.unit else "",
                            "最小值": f"{signal.minimum:.2f}" if signal.minimum is not None else "N/A",
                            "最大值": f"{signal.maximum:.2f}" if signal.maximum is not None else "N/A",
                            "缩放": f"{signal.scale:.4f}" if signal.scale is not None else "N/A",
                            "偏移": f"{signal.offset:.4f}" if signal.offset is not None else "N/A"
                        })
                    st.dataframe(pd.DataFrame(signal_details), use_container_width=True, hide_index=True)
                else:
                    st.info("该消息没有信号")
            except KeyError:
                st.error(f"未找到消息: {selected_message}")
    
    # 导出 JSON
    st.markdown("---")
    st.subheader("导出数据")
    
    if st.button("📥 导出为 JSON"):
        data = {
            "version": db.version if hasattr(db, 'version') else "",
            "nodes": [node.name for node in db.nodes],
            "messages": []
        }
        
        for message in db.messages:
            msg_data = {
                "id": message.frame_id,
                "name": message.name,
                "length": message.length,
                "senders": message.senders,
                "cycle_time": message.cycle_time,
                "signals": []
            }
            
            for signal in message.signals:
                sig_data = {
                    "name": signal.name,
                    "start": signal.start,
                    "length": signal.length,
                    "unit": signal.unit,
                    "minimum": signal.minimum,
                    "maximum": signal.maximum,
                    "scale": signal.scale,
                    "offset": signal.offset
                }
                msg_data["signals"].append(sig_data)
            
            data["messages"].append(msg_data)
        
        json_str = json.dumps(data, indent=2, ensure_ascii=False)
        st.download_button(
            label="下载 JSON 文件",
            data=json_str,
            file_name=f"{Path(uploaded_file.name).stem}.json",
            mime="application/json"
        )

else:
    st.info("👈 请在左侧上传 DBC 文件开始使用")
    
    st.markdown("""
    ### 功能特性
    
    - ✅ 自动解析 DBC 文件
    - ✅ 自动检测并修复常见错误（信号超出消息范围）
    - ✅ 查看节点、消息、信号信息
    - ✅ 导出为 JSON 格式
    - ✅ 支持在线使用，无需安装
    
    ### 使用说明
    
    1. 在左侧上传你的 DBC 文件
    2. 系统会自动解析并显示信息
    3. 如果文件有错误，系统会尝试自动修复
    4. 可以在不同标签页查看详细信息
    5. 可以导出为 JSON 格式
    """)

