#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CSV文件读取示例脚本
展示多种读取CSV文件的方法
"""

import csv
import pandas as pd
import os


def method1_csv_module(file_path):
    """方法1: 使用Python内置的csv模块"""
    print("=" * 50)
    print("方法1: 使用csv模块读取")
    print("=" * 50)
    
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            csv_reader = csv.reader(file)
            header = next(csv_reader)  # 读取表头
            print(f"表头: {header}")
            print("\n数据行:")
            for i, row in enumerate(csv_reader, 1):
                print(f"第{i}行: {row}")
    except FileNotFoundError:
        print(f"错误: 找不到文件 {file_path}")
    except Exception as e:
        print(f"错误: {e}")
    print()


def method2_csv_dict(file_path):
    """方法2: 使用csv.DictReader读取为字典"""
    print("=" * 50)
    print("方法2: 使用csv.DictReader读取为字典")
    print("=" * 50)
    
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            csv_reader = csv.DictReader(file)
            for i, row in enumerate(csv_reader, 1):
                print(f"第{i}行:")
                for key, value in row.items():
                    print(f"  {key}: {value}")
                print()
    except FileNotFoundError:
        print(f"错误: 找不到文件 {file_path}")
    except Exception as e:
        print(f"错误: {e}")
    print()


def method3_pandas(file_path):
    """方法3: 使用pandas读取"""
    print("=" * 50)
    print("方法3: 使用pandas读取")
    print("=" * 50)
    
    try:
        # 读取CSV文件
        df = pd.read_csv(file_path)
        
        # 显示基本信息
        print("数据形状:", df.shape)
        print("\n列名:", list(df.columns))
        print("\n前几行数据:")
        print(df.head())
        
        print("\n数据类型:")
        print(df.dtypes)
        
        print("\n基本统计信息:")
        print(df.describe())
        
    except FileNotFoundError:
        print(f"错误: 找不到文件 {file_path}")
    except ImportError:
        print("错误: 未安装pandas库，请运行: pip install pandas")
    except Exception as e:
        print(f"错误: {e}")
    print()


def create_sample_csv():
    """创建一个示例CSV文件"""
    sample_file = '/workspace/sample_data.csv'
    
    with open(sample_file, 'w', encoding='utf-8', newline='') as file:
        writer = csv.writer(file)
        # 写入表头
        writer.writerow(['姓名', '年龄', '城市', '分数'])
        # 写入数据
        writer.writerow(['张三', '25', '北京', '85.5'])
        writer.writerow(['李四', '30', '上海', '92.0'])
        writer.writerow(['王五', '28', '广州', '78.5'])
        writer.writerow(['赵六', '35', '深圳', '88.0'])
    
    print(f"已创建示例CSV文件: {sample_file}\n")
    return sample_file


if __name__ == "__main__":
    # 创建示例CSV文件
    csv_file = create_sample_csv()
    
    # 方法1: 使用csv模块
    method1_csv_module(csv_file)
    
    # 方法2: 使用DictReader
    method2_csv_dict(csv_file)
    
    # 方法3: 使用pandas
    method3_pandas(csv_file)
    
    print("=" * 50)
    print("其他有用的pandas操作示例:")
    print("=" * 50)
    
    try:
        df = pd.read_csv(csv_file)
        
        # 筛选数据
        print("\n1. 筛选年龄大于28的记录:")
        print(df[df['年龄'] > 28])
        
        # 排序
        print("\n2. 按分数降序排列:")
        print(df.sort_values('分数', ascending=False))
        
        # 选择特定列
        print("\n3. 只显示姓名和分数:")
        print(df[['姓名', '分数']])
        
        # 计算统计值
        print(f"\n4. 平均分数: {df['分数'].mean():.2f}")
        print(f"   最高分数: {df['分数'].max():.2f}")
        print(f"   最低分数: {df['分数'].min():.2f}")
        
    except ImportError:
        print("需要安装pandas来运行这些示例")
