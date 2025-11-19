#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CSV文件读取示例 - 使用Python内置模块
"""

import csv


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
    
    print(f"✓ 已创建示例CSV文件: {sample_file}\n")
    return sample_file


def read_csv_as_list(file_path):
    """方法1: 读取CSV为列表"""
    print("=" * 60)
    print("方法1: 使用csv.reader读取为列表")
    print("=" * 60)
    
    with open(file_path, 'r', encoding='utf-8') as file:
        csv_reader = csv.reader(file)
        header = next(csv_reader)  # 读取表头
        
        print(f"表头: {header}\n")
        
        data = []
        for row in csv_reader:
            data.append(row)
            
        print("所有数据:")
        for i, row in enumerate(data, 1):
            print(f"  第{i}行: {row}")
        
        return header, data


def read_csv_as_dict(file_path):
    """方法2: 读取CSV为字典列表"""
    print("\n" + "=" * 60)
    print("方法2: 使用csv.DictReader读取为字典")
    print("=" * 60)
    
    with open(file_path, 'r', encoding='utf-8') as file:
        csv_reader = csv.DictReader(file)
        
        data = []
        for i, row in enumerate(csv_reader, 1):
            data.append(row)
            print(f"\n第{i}行:")
            for key, value in row.items():
                print(f"  {key:6s}: {value}")
        
        return data


def analyze_data(header, data):
    """简单的数据分析"""
    print("\n" + "=" * 60)
    print("数据分析")
    print("=" * 60)
    
    print(f"\n总记录数: {len(data)}")
    
    # 计算年龄平均值
    ages = [int(row[1]) for row in data]
    avg_age = sum(ages) / len(ages)
    print(f"平均年龄: {avg_age:.1f}")
    
    # 计算分数平均值
    scores = [float(row[3]) for row in data]
    avg_score = sum(scores) / len(scores)
    max_score = max(scores)
    min_score = min(scores)
    
    print(f"平均分数: {avg_score:.2f}")
    print(f"最高分数: {max_score:.2f}")
    print(f"最低分数: {min_score:.2f}")
    
    # 找出最高分的人
    max_index = scores.index(max_score)
    print(f"最高分学生: {data[max_index][0]} ({max_score}分)")


def filter_data(header, data):
    """筛选数据示例"""
    print("\n" + "=" * 60)
    print("数据筛选示例")
    print("=" * 60)
    
    # 筛选年龄大于28的记录
    print("\n年龄大于28的记录:")
    print(f"{'姓名':6s} {'年龄':6s} {'城市':6s} {'分数':6s}")
    print("-" * 40)
    
    for row in data:
        if int(row[1]) > 28:
            print(f"{row[0]:6s} {row[1]:6s} {row[2]:6s} {row[3]:6s}")


def sort_data(header, data):
    """排序数据示例"""
    print("\n" + "=" * 60)
    print("数据排序示例")
    print("=" * 60)
    
    # 按分数降序排列
    sorted_data = sorted(data, key=lambda x: float(x[3]), reverse=True)
    
    print("\n按分数降序排列:")
    print(f"{'姓名':6s} {'年龄':6s} {'城市':6s} {'分数':6s}")
    print("-" * 40)
    
    for row in sorted_data:
        print(f"{row[0]:6s} {row[1]:6s} {row[2]:6s} {row[3]:6s}")


if __name__ == "__main__":
    print("CSV文件读取示例程序")
    print("=" * 60 + "\n")
    
    # 创建示例CSV文件
    csv_file = create_sample_csv()
    
    # 方法1: 读取为列表
    header, data = read_csv_as_list(csv_file)
    
    # 方法2: 读取为字典
    dict_data = read_csv_as_dict(csv_file)
    
    # 数据分析
    analyze_data(header, data)
    
    # 筛选数据
    filter_data(header, data)
    
    # 排序数据
    sort_data(header, data)
    
    print("\n" + "=" * 60)
    print("✓ 完成！")
    print("=" * 60)
