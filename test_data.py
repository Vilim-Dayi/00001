#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试数据生成脚本 - 用于快速测试库存管理系统
"""

import json
import datetime
import os
import sys
import uuid

def create_test_data():
    if getattr(sys, 'frozen', False):
        base_dir = os.path.dirname(sys.executable)
    else:
        base_dir = os.path.dirname(os.path.abspath(__file__))
    
    products_file = os.path.join(base_dir, "products.json")
    stock_logs_file = os.path.join(base_dir, "stock_logs.json")
    
    products = {
        "P001": {
            "product_id": "P001",
            "product_name": "iPhone 15 Pro",
            "category": "手机",
            "purchase_price": 6999.0,
            "selling_price": 8999.0,
            "stock_quantity": 5,
            "supplier": "苹果官方",
            "create_time": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "update_time": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        },
        "P002": {
            "product_id": "P002",
            "product_name": "华为Mate 60 Pro",
            "category": "手机",
            "purchase_price": 5999.0,
            "selling_price": 7999.0,
            "stock_quantity": 15,
            "supplier": "华为官方",
            "create_time": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "update_time": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        },
        "P003": {
            "product_id": "P003",
            "product_name": "MacBook Pro 14寸",
            "category": "笔记本电脑",
            "purchase_price": 14999.0,
            "selling_price": 17999.0,
            "stock_quantity": 3,
            "supplier": "苹果官方",
            "create_time": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "update_time": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        },
        "P004": {
            "product_id": "P004",
            "product_name": "联想ThinkPad X1",
            "category": "笔记本电脑",
            "purchase_price": 9999.0,
            "selling_price": 12999.0,
            "stock_quantity": 8,
            "supplier": "联想官方",
            "create_time": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "update_time": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        },
        "P005": {
            "product_id": "P005",
            "product_name": "AirPods Pro 2",
            "category": "耳机",
            "purchase_price": 1599.0,
            "selling_price": 1999.0,
            "stock_quantity": 25,
            "supplier": "苹果官方",
            "create_time": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "update_time": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
    }
    
    stock_logs = [
        {
            "log_id": 1,
            "log_uuid": str(uuid.uuid4()),
            "type": "新增商品",
            "product_id": "P001",
            "product_name": "iPhone 15 Pro",
            "quantity": 5,
            "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "details": "新增商品，分类: 手机, 进价: 6999.0, 售价: 8999.0"
        },
        {
            "log_id": 2,
            "log_uuid": str(uuid.uuid4()),
            "type": "新增商品",
            "product_id": "P002",
            "product_name": "华为Mate 60 Pro",
            "quantity": 15,
            "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "details": "新增商品，分类: 手机, 进价: 5999.0, 售价: 7999.0"
        }
    ]
    
    try:
        with open(products_file, 'w', encoding='utf-8') as f:
            json.dump(products, f, ensure_ascii=False, indent=2)
        print(f"测试商品数据已生成: {products_file}")
        
        with open(stock_logs_file, 'w', encoding='utf-8') as f:
            json.dump(stock_logs, f, ensure_ascii=False, indent=2)
        print(f"测试日志数据已生成: {stock_logs_file}")
        
        print("\n测试数据统计:")
        print(f"  - 商品总数: {len(products)} 种")
        print(f"  - 库存总量: {sum(p['stock_quantity'] for p in products.values())} 件")
        print(f"  - 低库存商品: {len([p for p in products.values() if p['stock_quantity'] < 10])} 种")
        print("\n现在可以运行 inventory_system.py 来测试系统功能了！")
        
    except IOError as e:
        print(f"生成测试数据失败: {e}")


if __name__ == "__main__":
    create_test_data()
