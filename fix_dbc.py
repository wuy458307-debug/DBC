#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
DBC 文件修复工具
用于修复 DBC 文件中信号超出消息范围的问题
"""

import sys
import re
from pathlib import Path


def fix_dbc_file(input_file, output_file=None):
    """修复 DBC 文件中的信号定义错误"""
    if output_file is None:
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
        # BO_ <id> <name>: <length> <sender>
        bo_match = re.match(r'BO_ (\d+) (\w+): (\d+) (\w+)', line)
        
        if bo_match:
            msg_id = bo_match.group(1)
            msg_name = bo_match.group(2)
            msg_length = int(bo_match.group(3))  # 字节数
            msg_bits = msg_length * 8  # 转换为位数
            
            # 先收集该消息的所有信号
            signal_lines = []
            max_sig_end = 0
            problem_signals = []
            
            i += 1
            while i < len(lines) and lines[i].strip().startswith('SG_'):
                sig_line = lines[i]
                signal_lines.append(sig_line)
                
                # SG_ <name> : <start>|<length>@<byte_order><sign> (<scale>,<offset>) [<min>|<max>] "<unit>" <receivers>
                sig_match = re.match(r'SG_ (\w+) : (\d+)\|(\d+)@', sig_line.strip())
                
                if sig_match:
                    sig_name = sig_match.group(1)
                    sig_start = int(sig_match.group(2))
                    sig_length = int(sig_match.group(3))
                    sig_end = sig_start + sig_length
                    
                    if sig_end > max_sig_end:
                        max_sig_end = sig_end
                    
                    # 检查信号是否超出当前消息范围
                    if sig_end > msg_bits:
                        problem_signals.append((sig_name, sig_start, sig_length, sig_end))
                
                i += 1
            
            # 如果发现信号超出范围，修复消息长度
            if max_sig_end > msg_bits:
                required_bytes = (max_sig_end + 7) // 8  # 向上取整到字节
                
                # 修复消息长度行
                new_line = f'BO_ {msg_id} {msg_name}: {required_bytes} {bo_match.group(4)}'
                fixed_lines.append(new_line)
                
                # 记录修复信息
                problem_sig_names = [s[0] for s in problem_signals]
                fixes_applied.append(
                    f"消息 {msg_name} (ID {msg_id}): "
                    f"长度从 {msg_length} 字节增加到 {required_bytes} 字节 "
                    f"(信号 {', '.join(problem_sig_names)} 需要 {max_sig_end} 位，消息需要 {required_bytes * 8} 位)"
                )
            else:
                # 没有超出，保持原样
                fixed_lines.append(line)
            
            # 添加所有信号行
            fixed_lines.extend(signal_lines)
        else:
            fixed_lines.append(line)
            i += 1
    
    # 写入修复后的文件
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write('\n'.join(fixed_lines))
    
    return output_file, fixes_applied


def main():
    if len(sys.argv) < 2:
        print("用法: python fix_dbc.py <dbc文件> [输出文件]")
        print("示例: python fix_dbc.py DECU_BYD_CANFD_20250305.dbc")
        sys.exit(1)
    
    input_file = Path(sys.argv[1])
    if not input_file.exists():
        print(f"错误: 文件不存在: {input_file}")
        sys.exit(1)
    
    output_file = Path(sys.argv[2]) if len(sys.argv) > 2 else None
    
    print(f"正在修复 DBC 文件: {input_file.name}")
    print("=" * 60)
    
    try:
        output_path, fixes = fix_dbc_file(input_file, output_file)
        
        print(f"\n修复完成！")
        print(f"输出文件: {output_path}")
        
        if fixes:
            print(f"\n应用的修复 ({len(fixes)} 处):")
            for i, fix in enumerate(fixes, 1):
                print(f"  {i}. {fix}")
        else:
            print("\n未发现需要修复的问题。")
            
    except Exception as e:
        print(f"错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

