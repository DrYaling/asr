#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CSV 文件读取示例脚本
演示使用 Python 读取 CSV 文件的多种方法
"""

import csv
import os


def read_csv_with_csv_module(filename):
    """
    方法 1: 使用标准库 csv 模块读取 CSV
    优点：不需要额外安装依赖，适合简单的 CSV 读取
    """
    print("=" * 60)
    print("方法 1: 使用 csv 模块读取")
    print("=" * 60)
    
    if not os.path.exists(filename):
        print(f"错误: 文件 '{filename}' 不存在")
        return
    
    with open(filename, 'r', encoding='utf-8') as file:
        csv_reader = csv.reader(file)
        
        # 读取表头
        headers = next(csv_reader)
        print(f"表头: {headers}")
        print()
        
        # 读取数据行
        print("数据行:")
        for row_num, row in enumerate(csv_reader, 1):
            print(f"  行 {row_num}: {row}")
    print()


def read_csv_with_dictreader(filename):
    """
    方法 2: 使用 csv.DictReader 读取 CSV
    优点：将每行数据转换为字典，便于按列名访问
    """
    print("=" * 60)
    print("方法 2: 使用 csv.DictReader 读取（字典格式）")
    print("=" * 60)
    
    if not os.path.exists(filename):
        print(f"错误: 文件 '{filename}' 不存在")
        return
    
    with open(filename, 'r', encoding='utf-8') as file:
        csv_reader = csv.DictReader(file)
        
        print("数据行（字典格式）:")
        for row_num, row in enumerate(csv_reader, 1):
            print(f"  行 {row_num}:")
            for key, value in row.items():
                print(f"    {key}: {value}")
            print()


def read_csv_with_pandas(filename):
    """
    方法 3: 使用 pandas 读取 CSV
    优点：功能强大，适合数据分析和处理
    需要安装：pip install pandas
    """
    print("=" * 60)
    print("方法 3: 使用 pandas 读取")
    print("=" * 60)
    
    try:
        import pandas as pd
        
        if not os.path.exists(filename):
            print(f"错误: 文件 '{filename}' 不存在")
            return
        
        # 读取 CSV
        df = pd.read_csv(filename)
        
        print("DataFrame 信息:")
        print(f"  形状: {df.shape} (行数: {df.shape[0]}, 列数: {df.shape[1]})")
        print(f"  列名: {list(df.columns)}")
        print()
        
        print("完整数据:")
        print(df)
        print()
        
        print("基本统计信息:")
        print(df.describe())
        print()
        
        # 按列访问
        if '姓名' in df.columns:
            print("所有姓名:")
            print(df['姓名'].tolist())
        
    except ImportError:
        print("pandas 未安装。请运行: pip install pandas")
        print()


def main():
    """主函数"""
    csv_file = 'sample_data.csv'
    
    print("\n" + "=" * 60)
    print("Python CSV 读取示例")
    print("=" * 60 + "\n")
    
    # 方法 1: 使用 csv 模块
    read_csv_with_csv_module(csv_file)
    
    # 方法 2: 使用 DictReader
    read_csv_with_dictreader(csv_file)
    
    # 方法 3: 使用 pandas
    read_csv_with_pandas(csv_file)


if __name__ == "__main__":
    main()
