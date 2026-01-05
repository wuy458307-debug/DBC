#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
DBC 文件解析工具
用于解析和查看 CAN 总线数据库文件（DBC）的内容
"""

import sys
import json
from pathlib import Path

try:
    import cantools
except ImportError:
    print("错误: 未安装 cantools 库")
    print("请运行: pip install cantools")
    sys.exit(1)


def parse_dbc_file(dbc_path):
    """解析 DBC 文件"""
    try:
        db = cantools.database.load_file(dbc_path)
        return db
    except Exception as e:
        print(f"解析 DBC 文件时出错: {e}")
        return None


def print_basic_info(db):
    """打印基本信息"""
    print("=" * 80)
    print("DBC 文件基本信息")
    print("=" * 80)
    print(f"版本: {db.version if hasattr(db, 'version') else 'N/A'}")
    print(f"节点数量: {len(db.nodes)}")
    print(f"消息数量: {len(db.messages)}")
    print(f"信号总数: {sum(len(msg.signals) for msg in db.messages)}")
    print()


def print_nodes(db):
    """打印所有节点"""
    if db.nodes:
        print("=" * 80)
        print("节点列表")
        print("=" * 80)
        for node in db.nodes:
            print(f"  - {node.name}")
        print()


def print_messages_summary(db):
    """打印消息摘要"""
    print("=" * 80)
    print("消息摘要")
    print("=" * 80)
    print(f"{'ID':<8} {'名称':<40} {'长度':<6} {'发送节点':<15} {'信号数':<8}")
    print("-" * 80)
    
    for message in db.messages:
        print(f"0x{message.frame_id:03X}  {message.name:<40} {message.length:<6} "
              f"{message.senders[0] if message.senders else 'N/A':<15} {len(message.signals):<8}")
    print()


def print_message_details(db, message_id=None, message_name=None):
    """打印消息详细信息"""
    if message_id is not None:
        try:
            message = db.get_message_by_frame_id(message_id)
        except KeyError:
            print(f"未找到 ID 为 0x{message_id:03X} 的消息")
            return
    elif message_name is not None:
        try:
            message = db.get_message_by_name(message_name)
        except KeyError:
            print(f"未找到名称为 '{message_name}' 的消息")
            return
    else:
        print("请指定消息 ID 或名称")
        return
    
    print("=" * 80)
    print(f"消息详细信息: {message.name}")
    print("=" * 80)
    print(f"ID: 0x{message.frame_id:03X} ({message.frame_id})")
    print(f"长度: {message.length} 字节")
    print(f"发送节点: {', '.join(message.senders) if message.senders else 'N/A'}")
    print(f"周期: {message.cycle_time} ms" if message.cycle_time else "周期: N/A")
    print(f"信号数量: {len(message.signals)}")
    print()
    
    if message.signals:
        print("信号列表:")
        print(f"{'名称':<50} {'起始位':<8} {'长度':<8} {'单位':<15} {'最小值':<12} {'最大值':<12}")
        print("-" * 120)
        for signal in message.signals:
            unit = signal.unit if signal.unit else ""
            min_val = f"{signal.minimum:.2f}" if signal.minimum is not None else "N/A"
            max_val = f"{signal.maximum:.2f}" if signal.maximum is not None else "N/A"
            print(f"{signal.name:<50} {signal.start:<8} {signal.length:<8} {unit:<15} {min_val:<12} {max_val:<12}")
    print()


def print_all_signals(db):
    """打印所有信号"""
    print("=" * 80)
    print("所有信号列表")
    print("=" * 80)
    
    signal_count = 0
    for message in db.messages:
        for signal in message.signals:
            signal_count += 1
            print(f"\n[{signal_count}] 信号: {signal.name}")
            print(f"    所属消息: {message.name} (ID: 0x{message.frame_id:03X})")
            print(f"    起始位: {signal.start}, 长度: {signal.length} 位")
            if signal.unit:
                print(f"    单位: {signal.unit}")
            if signal.minimum is not None and signal.maximum is not None:
                print(f"    范围: [{signal.minimum:.2f}, {signal.maximum:.2f}]")
            if signal.scale is not None and signal.offset is not None:
                print(f"    缩放: {signal.scale}, 偏移: {signal.offset}")
    
    print(f"\n总共 {signal_count} 个信号")


def export_to_json(db, output_file):
    """导出为 JSON 格式"""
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
                "offset": signal.offset,
                "is_signed": signal.is_signed,
                "is_float": signal.is_float
            }
            msg_data["signals"].append(sig_data)
        
        data["messages"].append(msg_data)
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    
    print(f"已导出到 JSON 文件: {output_file}")


def main():
    """主函数"""
    # 查找当前目录下的 DBC 文件
    dbc_files = list(Path('.').glob('*.dbc'))
    
    if not dbc_files:
        print("当前目录下未找到 DBC 文件")
        return
    
    # 如果有多个 DBC 文件，使用第一个
    dbc_file = dbc_files[0]
    if len(dbc_files) > 1:
        print(f"找到多个 DBC 文件，使用: {dbc_file.name}")
        print(f"其他文件: {[f.name for f in dbc_files[1:]]}\n")
    
    print(f"正在解析 DBC 文件: {dbc_file.name}\n")
    
    # 解析 DBC 文件
    db = parse_dbc_file(dbc_file)
    if db is None:
        return
    
    # 打印基本信息
    print_basic_info(db)
    
    # 打印节点
    print_nodes(db)
    
    # 打印消息摘要
    print_messages_summary(db)
    
    # 询问是否查看详细信息
    print("\n" + "=" * 80)
    print("使用说明:")
    print("=" * 80)
    print("1. 查看所有信号: python parse_dbc.py --all-signals")
    print("2. 查看特定消息: python parse_dbc.py --message-id <ID> 或 --message-name <名称>")
    print("3. 导出为 JSON: python parse_dbc.py --export-json <输出文件>")
    print("=" * 80)
    
    # 处理命令行参数
    if len(sys.argv) > 1:
        if '--all-signals' in sys.argv:
            print_all_signals(db)
        elif '--export-json' in sys.argv:
            idx = sys.argv.index('--export-json')
            if idx + 1 < len(sys.argv):
                output_file = sys.argv[idx + 1]
                export_to_json(db, output_file)
            else:
                export_to_json(db, f"{dbc_file.stem}.json")
        elif '--message-id' in sys.argv:
            idx = sys.argv.index('--message-id')
            if idx + 1 < len(sys.argv):
                try:
                    msg_id = int(sys.argv[idx + 1], 0)  # 支持 0x 格式
                    print_message_details(db, message_id=msg_id)
                except ValueError:
                    print("错误: 无效的消息 ID")
        elif '--message-name' in sys.argv:
            idx = sys.argv.index('--message-name')
            if idx + 1 < len(sys.argv):
                msg_name = sys.argv[idx + 1]
                print_message_details(db, message_name=msg_name)
        elif '--help' in sys.argv or '-h' in sys.argv:
            print("\n用法:")
            print("  python parse_dbc.py [选项]")
            print("\n选项:")
            print("  --all-signals          显示所有信号的详细信息")
            print("  --message-id <ID>      显示指定 ID 的消息详情（支持 0x 格式）")
            print("  --message-name <名称>  显示指定名称的消息详情")
            print("  --export-json [文件]   导出为 JSON 格式（默认: <dbc文件名>.json）")
            print("  --help, -h             显示帮助信息")


if __name__ == "__main__":
    main()

