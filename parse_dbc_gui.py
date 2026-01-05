#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
DBC 文件解析工具 - 图形界面版本
用于解析和查看 CAN 总线数据库文件（DBC）的内容
"""

import sys
import json
import re
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
from pathlib import Path

try:
    import cantools
except ImportError:
    messagebox.showerror("错误", "未安装 cantools 库\n请运行: pip install cantools")
    sys.exit(1)


class DBCViewer:
    def __init__(self, root):
        self.root = root
        self.root.title("DBC 文件解析工具")
        self.root.geometry("1200x800")
        
        self.db = None
        self.dbc_file = None
        
        self.create_widgets()
        
        # 自动加载当前目录下的 DBC 文件
        self.auto_load_dbc()
    
    def create_widgets(self):
        # 顶部工具栏
        toolbar = ttk.Frame(self.root, padding="10")
        toolbar.pack(fill=tk.X)
        
        ttk.Button(toolbar, text="打开 DBC 文件", command=self.load_dbc_file).pack(side=tk.LEFT, padx=5)
        ttk.Button(toolbar, text="刷新", command=self.refresh_view).pack(side=tk.LEFT, padx=5)
        ttk.Button(toolbar, text="导出 JSON", command=self.export_json).pack(side=tk.LEFT, padx=5)
        
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=10)
        
        ttk.Label(toolbar, text="当前文件:").pack(side=tk.LEFT, padx=5)
        self.file_label = ttk.Label(toolbar, text="未加载", foreground="gray")
        self.file_label.pack(side=tk.LEFT, padx=5)
        
        # 主内容区域 - 使用 Notebook 创建标签页
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 标签页1: 基本信息
        self.info_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.info_frame, text="基本信息")
        self.create_info_tab()
        
        # 标签页2: 节点列表
        self.nodes_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.nodes_frame, text="节点列表")
        self.create_nodes_tab()
        
        # 标签页3: 消息列表
        self.messages_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.messages_frame, text="消息列表")
        self.create_messages_tab()
        
        # 标签页4: 信号列表
        self.signals_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.signals_frame, text="信号列表")
        self.create_signals_tab()
        
        # 标签页5: 消息详情
        self.detail_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.detail_frame, text="消息详情")
        self.create_detail_tab()
    
    def create_info_tab(self):
        self.info_text = scrolledtext.ScrolledText(self.info_frame, wrap=tk.WORD, font=("Consolas", 10))
        self.info_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    
    def create_nodes_tab(self):
        # 节点列表树形视图
        tree_frame = ttk.Frame(self.nodes_frame)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.nodes_tree = ttk.Treeview(tree_frame, columns=("name",), show="tree headings", height=15)
        self.nodes_tree.heading("#0", text="序号")
        self.nodes_tree.heading("name", text="节点名称")
        self.nodes_tree.column("#0", width=80)
        self.nodes_tree.column("name", width=300)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.nodes_tree.yview)
        self.nodes_tree.configure(yscrollcommand=scrollbar.set)
        
        self.nodes_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def create_messages_tab(self):
        # 消息列表
        tree_frame = ttk.Frame(self.messages_frame)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        columns = ("id", "name", "length", "senders", "signals")
        self.messages_tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=15)
        
        self.messages_tree.heading("id", text="ID (十六进制)")
        self.messages_tree.heading("name", text="消息名称")
        self.messages_tree.heading("length", text="长度(字节)")
        self.messages_tree.heading("senders", text="发送节点")
        self.messages_tree.heading("signals", text="信号数")
        
        self.messages_tree.column("id", width=120)
        self.messages_tree.column("name", width=250)
        self.messages_tree.column("length", width=100)
        self.messages_tree.column("senders", width=150)
        self.messages_tree.column("signals", width=100)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.messages_tree.yview)
        self.messages_tree.configure(yscrollcommand=scrollbar.set)
        
        self.messages_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 双击查看详情
        self.messages_tree.bind("<Double-1>", self.on_message_double_click)
    
    def create_signals_tab(self):
        # 信号列表
        tree_frame = ttk.Frame(self.signals_frame)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        columns = ("message", "name", "start", "length", "unit", "min", "max")
        self.signals_tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=15)
        
        self.signals_tree.heading("message", text="所属消息")
        self.signals_tree.heading("name", text="信号名称")
        self.signals_tree.heading("start", text="起始位")
        self.signals_tree.heading("length", text="长度(位)")
        self.signals_tree.heading("unit", text="单位")
        self.signals_tree.heading("min", text="最小值")
        self.signals_tree.heading("max", text="最大值")
        
        self.signals_tree.column("message", width=200)
        self.signals_tree.column("name", width=300)
        self.signals_tree.column("start", width=80)
        self.signals_tree.column("length", width=80)
        self.signals_tree.column("unit", width=100)
        self.signals_tree.column("min", width=100)
        self.signals_tree.column("max", width=100)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.signals_tree.yview)
        self.signals_tree.configure(yscrollcommand=scrollbar.set)
        
        self.signals_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def create_detail_tab(self):
        # 消息选择
        select_frame = ttk.Frame(self.detail_frame)
        select_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(select_frame, text="选择消息:").pack(side=tk.LEFT, padx=5)
        self.message_var = tk.StringVar()
        self.message_combo = ttk.Combobox(select_frame, textvariable=self.message_var, width=40, state="readonly")
        self.message_combo.pack(side=tk.LEFT, padx=5)
        self.message_combo.bind("<<ComboboxSelected>>", self.on_message_selected)
        
        ttk.Button(select_frame, text="查看详情", command=self.show_message_detail).pack(side=tk.LEFT, padx=5)
        
        # 详情显示
        self.detail_text = scrolledtext.ScrolledText(self.detail_frame, wrap=tk.WORD, font=("Consolas", 10))
        self.detail_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    
    def auto_load_dbc(self):
        """自动加载当前目录下的 DBC 文件"""
        dbc_files = list(Path('.').glob('*.dbc'))
        if dbc_files:
            self.dbc_file = dbc_files[0]
            self.load_dbc()
    
    def load_dbc_file(self):
        """打开文件对话框选择 DBC 文件"""
        file_path = filedialog.askopenfilename(
            title="选择 DBC 文件",
            filetypes=[("DBC files", "*.dbc"), ("All files", "*.*")]
        )
        if file_path:
            self.dbc_file = Path(file_path)
            self.load_dbc()
    
    def load_dbc(self):
        """加载并解析 DBC 文件"""
        if not self.dbc_file or not self.dbc_file.exists():
            messagebox.showerror("错误", "DBC 文件不存在")
            return
        
        # 首先尝试标准模式
        try:
            self.db = cantools.database.load_file(str(self.dbc_file))
            self.file_label.config(text=self.dbc_file.name, foreground="black")
            self.refresh_view()
            messagebox.showinfo("成功", f"成功加载 DBC 文件:\n{self.dbc_file.name}")
            return
        except Exception as e:
            error_msg = str(e)
            
            # 检查是否是信号超出消息范围的错误
            is_signal_overflow = "does not fit in message" in error_msg or "信号" in error_msg
            
            if is_signal_overflow:
                # 询问是否自动修复
                response = messagebox.askyesnocancel(
                    "检测到 DBC 文件错误",
                    f"DBC 文件包含错误:\n{self.dbc_file.name}\n\n"
                    f"错误: {error_msg}\n\n"
                    f"是否自动修复此文件？\n"
                    f"（将创建修复后的文件）"
                )
                
                if response:  # 用户选择"是"
                    try:
                        fixed_file, fixes = self.fix_dbc_file(self.dbc_file)
                        if fixes:
                            # 尝试加载修复后的文件
                            self.dbc_file = fixed_file
                            self.db = cantools.database.load_file(str(self.dbc_file))
                            self.file_label.config(text=self.dbc_file.name, foreground="green")
                            self.refresh_view()
                            
                            fix_summary = "\n".join([f"  {i+1}. {fix}" for i, fix in enumerate(fixes)])
                            messagebox.showinfo("修复成功", 
                                f"已成功修复 DBC 文件！\n\n"
                                f"修复后的文件: {fixed_file.name}\n\n"
                                f"修复内容:\n{fix_summary}")
                            return
                    except Exception as fix_error:
                        messagebox.showerror("修复失败", 
                            f"自动修复失败:\n{str(fix_error)}\n\n"
                            f"请手动使用 fix_dbc.py 工具修复")
                elif response is False:  # 用户选择"否"，尝试宽松模式
                    try:
                        import inspect
                        sig = inspect.signature(cantools.database.load_file)
                        if 'strict' in sig.parameters:
                            self.db = cantools.database.load_file(str(self.dbc_file), strict=False)
                            self.file_label.config(text=self.dbc_file.name, foreground="orange")
                            self.refresh_view()
                            messagebox.showwarning("警告", 
                                f"DBC 文件包含错误，已使用宽松模式加载:\n{self.dbc_file.name}\n\n"
                                f"原始错误: {error_msg}\n\n"
                                f"建议: 使用修复工具修复文件以获得准确结果")
                            return
                    except:
                        pass
            
            # 如果都失败了，显示详细错误信息
            error_detail = f"""解析 DBC 文件失败

文件: {self.dbc_file.name}

错误信息:
{error_msg}

可能的原因:
1. 信号定义超出消息范围
2. 消息长度定义不正确
3. 信号起始位或长度有误
4. DBC 文件格式不完整

建议:
- 使用自动修复功能（如果可用）
- 检查 DBC 文件中提到的消息和信号定义
- 确认消息长度是否足够容纳所有信号
- 检查信号的起始位和长度是否正确"""
            
            messagebox.showerror("错误", error_detail)
            self.db = None
    
    def refresh_view(self):
        """刷新所有视图"""
        if self.db is None:
            return
        
        self.update_info_tab()
        self.update_nodes_tab()
        self.update_messages_tab()
        self.update_signals_tab()
        self.update_detail_tab()
    
    def update_info_tab(self):
        """更新基本信息标签页"""
        self.info_text.delete(1.0, tk.END)
        
        info = f"""DBC 文件基本信息
{'='*60}

文件路径: {self.dbc_file}
版本: {self.db.version if hasattr(self.db, 'version') else 'N/A'}

统计信息:
  节点数量: {len(self.db.nodes)}
  消息数量: {len(self.db.messages)}
  信号总数: {sum(len(msg.signals) for msg in self.db.messages)}

节点列表:
"""
        for i, node in enumerate(self.db.nodes, 1):
            info += f"  {i}. {node.name}\n"
        
        self.info_text.insert(1.0, info)
    
    def update_nodes_tab(self):
        """更新节点列表标签页"""
        # 清空现有内容
        for item in self.nodes_tree.get_children():
            self.nodes_tree.delete(item)
        
        # 添加节点
        for i, node in enumerate(self.db.nodes, 1):
            self.nodes_tree.insert("", tk.END, text=str(i), values=(node.name,))
    
    def update_messages_tab(self):
        """更新消息列表标签页"""
        # 清空现有内容
        for item in self.messages_tree.get_children():
            self.messages_tree.delete(item)
        
        # 添加消息
        for message in self.db.messages:
            msg_id = f"0x{message.frame_id:03X} ({message.frame_id})"
            senders = ", ".join(message.senders) if message.senders else "N/A"
            self.messages_tree.insert("", tk.END, values=(
                msg_id,
                message.name,
                message.length,
                senders,
                len(message.signals)
            ))
    
    def update_signals_tab(self):
        """更新信号列表标签页"""
        # 清空现有内容
        for item in self.signals_tree.get_children():
            self.signals_tree.delete(item)
        
        # 添加信号
        signal_count = 0
        for message in self.db.messages:
            for signal in message.signals:
                signal_count += 1
                unit = signal.unit if signal.unit else ""
                min_val = f"{signal.minimum:.2f}" if signal.minimum is not None else "N/A"
                max_val = f"{signal.maximum:.2f}" if signal.maximum is not None else "N/A"
                
                self.signals_tree.insert("", tk.END, values=(
                    message.name,
                    signal.name,
                    signal.start,
                    signal.length,
                    unit,
                    min_val,
                    max_val
                ))
    
    def update_detail_tab(self):
        """更新消息详情标签页"""
        # 更新下拉列表
        if self.db:
            message_names = [msg.name for msg in self.db.messages]
            self.message_combo['values'] = message_names
            if message_names:
                self.message_combo.current(0)
                self.show_message_detail()
    
    def on_message_double_click(self, event):
        """双击消息列表项时切换到详情标签页"""
        selection = self.messages_tree.selection()
        if selection:
            item = self.messages_tree.item(selection[0])
            message_name = item['values'][1]  # 消息名称在第二列
            self.message_combo.set(message_name)
            self.notebook.select(4)  # 切换到详情标签页
            self.show_message_detail()
    
    def on_message_selected(self, event=None):
        """消息选择改变时自动显示详情"""
        self.show_message_detail()
    
    def show_message_detail(self):
        """显示选中消息的详细信息"""
        message_name = self.message_var.get()
        if not message_name or not self.db:
            return
        
        try:
            message = self.db.get_message_by_name(message_name)
        except KeyError:
            self.detail_text.delete(1.0, tk.END)
            self.detail_text.insert(1.0, f"未找到消息: {message_name}")
            return
        
        # 构建详细信息
        detail = f"""消息详细信息: {message.name}
{'='*60}

基本信息:
  ID: 0x{message.frame_id:03X} ({message.frame_id})
  长度: {message.length} 字节
  发送节点: {', '.join(message.senders) if message.senders else 'N/A'}
  周期: {message.cycle_time} ms
  信号数量: {len(message.signals)}

信号列表:
{'='*60}
"""
        
        if message.signals:
            detail += f"{'信号名称':<50} {'起始位':<10} {'长度':<10} {'单位':<15} {'最小值':<15} {'最大值':<15}\n"
            detail += "-" * 120 + "\n"
            
            for signal in message.signals:
                unit = signal.unit if signal.unit else ""
                min_val = f"{signal.minimum:.2f}" if signal.minimum is not None else "N/A"
                max_val = f"{signal.maximum:.2f}" if signal.maximum is not None else "N/A"
                scale = f"{signal.scale:.4f}" if signal.scale is not None else "N/A"
                offset = f"{signal.offset:.4f}" if signal.offset is not None else "N/A"
                
                detail += f"{signal.name:<50} {signal.start:<10} {signal.length:<10} {unit:<15} {min_val:<15} {max_val:<15}\n"
                if signal.scale is not None or signal.offset is not None:
                    detail += f"  缩放: {scale}, 偏移: {offset}\n"
        else:
            detail += "  无信号\n"
        
        self.detail_text.delete(1.0, tk.END)
        self.detail_text.insert(1.0, detail)
    
    def fix_dbc_file(self, input_file):
        """修复 DBC 文件中的信号定义错误"""
        output_file = input_file.parent / f"{input_file.stem}_fixed.dbc"
        
        with open(input_file, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        
        lines = content.split('\n')
        fixed_lines = []
        i = 0
        fixes_applied = []
        
        while i < len(lines):
            line = lines[i]
            
            # 检查是否是消息定义行
            bo_match = re.match(r'BO_ (\d+) (\w+): (\d+) (\w+)', line)
            
            if bo_match:
                msg_id = bo_match.group(1)
                msg_name = bo_match.group(2)
                msg_length = int(bo_match.group(3))
                msg_bits = msg_length * 8
                
                # 先收集该消息的所有信号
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
                
                # 如果发现信号超出范围，修复消息长度
                if max_sig_end > msg_bits:
                    required_bytes = (max_sig_end + 7) // 8
                    new_line = f'BO_ {msg_id} {msg_name}: {required_bytes} {bo_match.group(4)}'
                    fixed_lines.append(new_line)
                    
                    problem_sig_names = [s[0] for s in problem_signals]
                    fixes_applied.append(
                        f"消息 {msg_name} (ID {msg_id}): "
                        f"长度从 {msg_length} 字节增加到 {required_bytes} 字节 "
                        f"(信号 {', '.join(problem_sig_names)} 需要 {max_sig_end} 位)"
                    )
                else:
                    fixed_lines.append(line)
                
                fixed_lines.extend(signal_lines)
            else:
                fixed_lines.append(line)
                i += 1
        
        # 写入修复后的文件
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write('\n'.join(fixed_lines))
        
        return output_file, fixes_applied
    
    def export_json(self):
        """导出为 JSON 格式"""
        if not self.db:
            messagebox.showwarning("警告", "请先加载 DBC 文件")
            return
        
        file_path = filedialog.asksaveasfilename(
            title="保存 JSON 文件",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if file_path:
            try:
                data = {
                    "version": self.db.version if hasattr(self.db, 'version') else "",
                    "nodes": [node.name for node in self.db.nodes],
                    "messages": []
                }
                
                for message in self.db.messages:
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
                            "offset": signal.offset,
                            "is_signed": signal.is_signed,
                            "is_float": signal.is_float
                        }
                        msg_data["signals"].append(sig_data)
                    
                    data["messages"].append(msg_data)
                
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=2, ensure_ascii=False)
                
                messagebox.showinfo("成功", f"已成功导出到:\n{file_path}")
            except Exception as e:
                messagebox.showerror("错误", f"导出失败:\n{str(e)}")


def main():
    root = tk.Tk()
    app = DBCViewer(root)
    root.mainloop()


if __name__ == "__main__":
    main()

