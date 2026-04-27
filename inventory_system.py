#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
商品库存管理系统
"""

import json
import csv
import datetime
import os
import uuid
import sys
from typing import Dict, List, Any, Optional


class InventorySystem:
    REQUIRED_PRODUCT_FIELDS = [
        'product_id', 'product_name', 'category',
        'purchase_price', 'selling_price', 'stock_quantity', 'supplier'
    ]
    
    DEFAULT_CONFIG = {
        'low_stock_threshold': 10,
        'version': '1.0'
    }
    
    def __init__(self):
        if getattr(sys, 'frozen', False):
            self.base_dir = os.path.dirname(sys.executable)
        else:
            self.base_dir = os.path.dirname(os.path.abspath(__file__))
        
        self.products_file = os.path.join(self.base_dir, "products.json")
        self.stock_logs_file = os.path.join(self.base_dir, "stock_logs.json")
        self.config_file = os.path.join(self.base_dir, "config.json")
        
        self.products: Dict[str, Dict[str, Any]] = {}
        self.stock_logs: List[Dict[str, Any]] = []
        self.config: Dict[str, Any] = self.DEFAULT_CONFIG.copy()
        self.low_stock_threshold = self.DEFAULT_CONFIG['low_stock_threshold']
        
        self._load_data()
        self._check_low_stock()
    
    def _load_config(self):
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    loaded_config = json.load(f)
                    if isinstance(loaded_config, dict):
                        self.config.update(loaded_config)
                        self.low_stock_threshold = self.config.get(
                            'low_stock_threshold', 
                            self.DEFAULT_CONFIG['low_stock_threshold']
                        )
            except (json.JSONDecodeError, IOError) as e:
                print(f"警告: 加载配置文件时出错: {e}")
    
    def _save_config(self):
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, ensure_ascii=False, indent=2)
            return True
        except IOError as e:
            print(f"错误: 保存配置文件失败: {e}")
            return False
    
    def _validate_product(self, product: Dict[str, Any]) -> tuple[bool, str]:
        for field in self.REQUIRED_PRODUCT_FIELDS:
            if field not in product:
                return False, f"缺少必需字段: {field}"
        
        if not isinstance(product.get('purchase_price'), (int, float)):
            return False, "进价必须是数字类型"
        if product['purchase_price'] <= 0:
            return False, "进价必须大于0"
        
        if not isinstance(product.get('selling_price'), (int, float)):
            return False, "售价必须是数字类型"
        if product['selling_price'] <= 0:
            return False, "售价必须大于0"
        
        if not isinstance(product.get('stock_quantity'), int):
            try:
                product['stock_quantity'] = int(product['stock_quantity'])
            except (TypeError, ValueError):
                return False, "库存数量必须是整数类型"
        
        if product['stock_quantity'] < 0:
            return False, "库存数量不能为负数"
        
        return True, ""
    
    def _load_data(self):
        self._load_config()
        
        if os.path.exists(self.products_file):
            try:
                with open(self.products_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    if isinstance(data, dict):
                        valid_products = {}
                        invalid_count = 0
                        
                        for product_id, product in data.items():
                            is_valid, error_msg = self._validate_product(product)
                            if is_valid:
                                valid_products[product_id] = product
                            else:
                                print(f"警告: 商品 {product_id} 数据无效，已跳过: {error_msg}")
                                invalid_count += 1
                        
                        self.products = valid_products
                        if invalid_count > 0:
                            print(f"警告: 共跳过 {invalid_count} 个无效商品数据")
            except (json.JSONDecodeError, IOError) as e:
                print(f"警告: 加载商品数据时出错: {e}")
        
        if os.path.exists(self.stock_logs_file):
            try:
                with open(self.stock_logs_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    if isinstance(data, list):
                        valid_logs = []
                        for log in data:
                            if isinstance(log, dict) and 'log_id' in log:
                                valid_logs.append(log)
                        self.stock_logs = valid_logs
            except (json.JSONDecodeError, IOError) as e:
                print(f"警告: 加载库存日志时出错: {e}")
    
    def _save_products(self):
        try:
            with open(self.products_file, 'w', encoding='utf-8') as f:
                json.dump(self.products, f, ensure_ascii=False, indent=2)
        except IOError as e:
            print(f"错误: 保存商品数据失败: {e}")
            return False
        return True
    
    def _save_stock_logs(self):
        try:
            with open(self.stock_logs_file, 'w', encoding='utf-8') as f:
                json.dump(self.stock_logs, f, ensure_ascii=False, indent=2)
        except IOError as e:
            print(f"错误: 保存库存日志失败: {e}")
            return False
        return True
    
    def _get_next_log_id(self) -> int:
        if not self.stock_logs:
            return 1
        max_id = max(log.get('log_id', 0) for log in self.stock_logs)
        return max_id + 1
    
    def _add_log(self, log_type: str, product_id: str, product_name: str, 
                 quantity: int, details: str = ""):
        log = {
            "log_id": self._get_next_log_id(),
            "log_uuid": str(uuid.uuid4()),
            "type": log_type,
            "product_id": product_id,
            "product_name": product_name,
            "quantity": quantity,
            "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "details": details
        }
        self.stock_logs.append(log)
        if not self._save_stock_logs():
            self.stock_logs.pop()
            print("警告: 日志保存失败！")
    
    def _check_low_stock(self):
        low_stock_items = []
        for product_id, product in self.products.items():
            if product.get('stock_quantity', 0) < self.low_stock_threshold:
                low_stock_items.append(product)
        
        if low_stock_items:
            print("\n" + "="*50)
            print("库存预警！以下商品库存不足：")
            print("="*50)
            for item in low_stock_items:
                print(f"商品编号: {item['product_id']}")
                print(f"商品名称: {item['product_name']}")
                print(f"当前库存: {item['stock_quantity']}")
                print(f"预警值: {self.low_stock_threshold}")
                print("-"*30)
            print("="*50 + "\n")
    
    def _get_valid_product_id(self) -> str:
        while True:
            product_id = input("请输入商品编号: ").strip()
            if not product_id:
                print("错误: 商品编号不能为空！")
                continue
            if product_id in self.products:
                print(f"错误: 商品编号 {product_id} 已存在！")
                continue
            return product_id
    
    def _get_valid_number(self, prompt: str, min_value: float = None, 
                          max_value: float = None, allow_zero: bool = True) -> float:
        while True:
            value_str = input(prompt).strip()
            try:
                value = float(value_str)
                if min_value is not None and value < min_value:
                    print(f"错误: 数值不能小于 {min_value}！")
                    continue
                if max_value is not None and value > max_value:
                    print(f"错误: 数值不能大于 {max_value}！")
                    continue
                if not allow_zero and value == 0:
                    print("错误: 数值不能为零！")
                    continue
                return value
            except ValueError:
                print("错误: 请输入有效的数字！")
    
    def _get_valid_integer(self, prompt: str, min_value: int = None, 
                           max_value: int = None, allow_zero: bool = True) -> int:
        while True:
            value_str = input(prompt).strip()
            try:
                value = int(value_str)
                if min_value is not None and value < min_value:
                    print(f"错误: 数值不能小于 {min_value}！")
                    continue
                if max_value is not None and value > max_value:
                    print(f"错误: 数值不能大于 {max_value}！")
                    continue
                if not allow_zero and value == 0:
                    print("错误: 数值不能为零！")
                    continue
                return value
            except ValueError:
                print("错误: 请输入有效的整数！")
    
    def add_product(self):
        print("\n" + "="*50)
        print("新增商品")
        print("="*50)
        
        product_id = self._get_valid_product_id()
        product_name = input("请输入商品名称: ").strip()
        while not product_name:
            print("错误: 商品名称不能为空！")
            product_name = input("请输入商品名称: ").strip()
        
        category = input("请输入商品分类: ").strip()
        while not category:
            print("错误: 商品分类不能为空！")
            category = input("请输入商品分类: ").strip()
        
        purchase_price = self._get_valid_number(
            "请输入商品进价: ", min_value=0, allow_zero=False
        )
        
        selling_price = self._get_valid_number(
            "请输入商品售价: ", min_value=0, allow_zero=False
        )
        
        if selling_price < purchase_price:
            print(f"\n警告: 售价 ({selling_price}) 低于进价 ({purchase_price})，将导致亏损！")
            confirm = input("是否继续？(y/n): ").strip().lower()
            if confirm != 'y':
                print("操作已取消。")
                return
        
        stock_quantity = self._get_valid_integer(
            "请输入商品库存数量: ", min_value=0
        )
        
        supplier = input("请输入供应商: ").strip()
        while not supplier:
            print("错误: 供应商不能为空！")
            supplier = input("请输入供应商: ").strip()
        
        product = {
            "product_id": product_id,
            "product_name": product_name,
            "category": category,
            "purchase_price": purchase_price,
            "selling_price": selling_price,
            "stock_quantity": stock_quantity,
            "supplier": supplier,
            "create_time": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "update_time": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        original_products = self.products.copy()
        self.products[product_id] = product
        
        if self._save_products():
            print(f"\n商品 {product_name} 添加成功！")
            self._add_log(
                "新增商品",
                product_id,
                product_name,
                stock_quantity,
                f"新增商品，分类: {category}, 进价: {purchase_price}, 售价: {selling_price}"
            )
        else:
            self.products = original_products
            print("\n商品添加失败！")
    
    def _find_product_by_id(self, input_id: str = None) -> Optional[str]:
        if input_id is None:
            product_id = input("请输入商品编号: ").strip()
        else:
            product_id = input_id.strip()
        
        if not product_id:
            print("错误: 商品编号不能为空！")
            return None
        
        if product_id in self.products:
            return product_id
        
        found_id = None
        for existing_id in self.products.keys():
            if existing_id.lower() == product_id.lower():
                found_id = existing_id
                break
        
        if found_id:
            confirm = input(f"是否指的是商品编号 {found_id}？(y/n): ").strip().lower()
            if confirm == 'y':
                return found_id
        
        print(f"错误: 商品编号 {product_id} 不存在！")
        return None
    
    def _display_product(self, product: Dict[str, Any]):
        print("\n商品信息:")
        print(f"  商品编号: {product['product_id']}")
        print(f"  商品名称: {product['product_name']}")
        print(f"  分类: {product['category']}")
        print(f"  进价: {product['purchase_price']}")
        print(f"  售价: {product['selling_price']}")
        print(f"  库存数量: {product['stock_quantity']}")
        print(f"  供应商: {product['supplier']}")
        print(f"  创建时间: {product['create_time']}")
        print(f"  更新时间: {product['update_time']}")
        print(f"  单件利润: {product['selling_price'] - product['purchase_price']}")
    
    def modify_product(self):
        print("\n" + "="*50)
        print("修改商品")
        print("="*50)
        
        if not self.products:
            print("当前没有商品数据！")
            return
        
        product_id = self._find_product_by_id()
        if not product_id:
            return
        
        product = self.products[product_id]
        self._display_product(product)
        
        original_product = product.copy()
        
        print("\n请输入新的信息（直接回车表示不修改）:")
        
        modified_fields = []
        
        new_name = input(f"商品名称 [{product['product_name']}]: ").strip()
        if new_name and new_name != product['product_name']:
            product['product_name'] = new_name
            modified_fields.append(f"名称: {original_product['product_name']} -> {new_name}")
        
        new_category = input(f"分类 [{product['category']}]: ").strip()
        if new_category and new_category != product['category']:
            product['category'] = new_category
            modified_fields.append(f"分类: {original_product['category']} -> {new_category}")
        
        new_purchase_price = input(f"进价 [{product['purchase_price']}]: ").strip()
        if new_purchase_price:
            try:
                price = float(new_purchase_price)
                if price > 0:
                    if price != product['purchase_price']:
                        modified_fields.append(f"进价: {original_product['purchase_price']} -> {price}")
                    product['purchase_price'] = price
                else:
                    print("警告: 进价必须大于0，保持原值不变")
            except ValueError:
                print("警告: 输入无效，保持原值不变")
        
        new_selling_price = input(f"售价 [{product['selling_price']}]: ").strip()
        if new_selling_price:
            try:
                price = float(new_selling_price)
                if price > 0:
                    if price != product['selling_price']:
                        modified_fields.append(f"售价: {original_product['selling_price']} -> {price}")
                    product['selling_price'] = price
                else:
                    print("警告: 售价必须大于0，保持原值不变")
            except ValueError:
                print("警告: 输入无效，保持原值不变")
        
        new_supplier = input(f"供应商 [{product['supplier']}]: ").strip()
        if new_supplier and new_supplier != product['supplier']:
            product['supplier'] = new_supplier
            modified_fields.append(f"供应商: {original_product['supplier']} -> {new_supplier}")
        
        if not modified_fields:
            print("\n没有修改任何字段，操作已取消。")
            return
        
        if product['selling_price'] < product['purchase_price']:
            print(f"\n警告: 售价 ({product['selling_price']}) 低于进价 ({product['purchase_price']})，将导致亏损！")
            confirm = input("是否继续？(y/n): ").strip().lower()
            if confirm != 'y':
                self.products[product_id] = original_product
                print("操作已取消。")
                return
        
        product['update_time'] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        if self._save_products():
            details = "修改商品: " + "; ".join(modified_fields)
            print(f"\n商品 {product['product_name']} 修改成功！")
            self._add_log(
                "修改商品",
                product_id,
                product['product_name'],
                0,
                details
            )
        else:
            self.products[product_id] = original_product
            print("\n商品修改失败！")
    
    def delete_product(self):
        print("\n" + "="*50)
        print("删除商品")
        print("="*50)
        
        if not self.products:
            print("当前没有商品数据！")
            return
        
        product_id = self._find_product_by_id()
        if not product_id:
            return
        
        product = self.products[product_id]
        self._display_product(product)
        
        confirm = input("\n确定要删除这个商品吗？(y/n): ").strip().lower()
        if confirm != 'y':
            print("删除操作已取消。")
            return
        
        original_products = self.products.copy()
        del self.products[product_id]
        
        if self._save_products():
            print(f"\n商品 {product['product_name']} 删除成功！")
            self._add_log(
                "删除商品",
                product_id,
                product['product_name'],
                0,
                f"删除商品，原库存: {product['stock_quantity']}"
            )
        else:
            self.products = original_products
            print("\n商品删除失败！")
    
    def stock_in(self):
        print("\n" + "="*50)
        print("商品入库")
        print("="*50)
        
        if not self.products:
            print("当前没有商品数据！")
            return
        
        product_id = self._find_product_by_id()
        if not product_id:
            return
        
        product = self.products[product_id]
        self._display_product(product)
        
        quantity = self._get_valid_integer(
            "\n请输入入库数量: ", min_value=1, allow_zero=False
        )
        
        new_stock = product['stock_quantity'] + quantity
        new_update_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        original_stock = product['stock_quantity']
        original_update_time = product['update_time']
        
        product['stock_quantity'] = new_stock
        product['update_time'] = new_update_time
        
        if self._save_products():
            print(f"\n入库成功！")
            print(f"商品: {product['product_name']}")
            print(f"入库数量: {quantity}")
            print(f"当前库存: {product['stock_quantity']}")
            
            self._add_log(
                "入库",
                product_id,
                product['product_name'],
                quantity,
                f"入库 {quantity} 件，入库后库存: {product['stock_quantity']}"
            )
            
            self._check_low_stock()
        else:
            product['stock_quantity'] = original_stock
            product['update_time'] = original_update_time
            print("\n入库失败！")
    
    def stock_out(self):
        print("\n" + "="*50)
        print("商品出库")
        print("="*50)
        
        if not self.products:
            print("当前没有商品数据！")
            return
        
        product_id = self._find_product_by_id()
        if not product_id:
            return
        
        product = self.products[product_id]
        self._display_product(product)
        
        if product['stock_quantity'] == 0:
            print(f"\n商品 {product['product_name']} 库存为0，无法出库！")
            return
        
        quantity = self._get_valid_integer(
            "\n请输入出库数量: ", 
            min_value=1, 
            max_value=product['stock_quantity'],
            allow_zero=False
        )
        
        new_stock = product['stock_quantity'] - quantity
        new_update_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        original_stock = product['stock_quantity']
        original_update_time = product['update_time']
        
        product['stock_quantity'] = new_stock
        product['update_time'] = new_update_time
        
        if self._save_products():
            print(f"\n出库成功！")
            print(f"商品: {product['product_name']}")
            print(f"出库数量: {quantity}")
            print(f"当前库存: {product['stock_quantity']}")
            
            self._add_log(
                "出库",
                product_id,
                product['product_name'],
                quantity,
                f"出库 {quantity} 件，出库后库存: {product['stock_quantity']}"
            )
            
            self._check_low_stock()
        else:
            product['stock_quantity'] = original_stock
            product['update_time'] = original_update_time
            print("\n出库失败！")
    
    def query_products(self):
        print("\n" + "="*50)
        print("商品查询")
        print("="*50)
        
        if not self.products:
            print("当前没有商品数据！")
            return
        
        print("\n请选择查询方式:")
        print("1. 按商品名称查询")
        print("2. 按分类查询")
        print("3. 按供应商查询")
        print("4. 查询所有商品")
        
        choice = input("\n请输入选项 (1-4): ").strip()
        
        results = []
        
        if choice == '1':
            keyword = input("请输入商品名称关键字: ").strip()
            if not keyword:
                print("错误: 关键字不能为空！")
                return
            
            for product in self.products.values():
                if keyword.lower() in product['product_name'].lower():
                    results.append(product)
        
        elif choice == '2':
            keyword = input("请输入分类关键字: ").strip()
            if not keyword:
                print("错误: 关键字不能为空！")
                return
            
            for product in self.products.values():
                if keyword.lower() in product['category'].lower():
                    results.append(product)
        
        elif choice == '3':
            keyword = input("请输入供应商关键字: ").strip()
            if not keyword:
                print("错误: 关键字不能为空！")
                return
            
            for product in self.products.values():
                if keyword.lower() in product['supplier'].lower():
                    results.append(product)
        
        elif choice == '4':
            results = list(self.products.values())
        
        else:
            print("错误: 无效的选项！")
            return
        
        if not results:
            print("\n没有找到匹配的商品。")
            return
        
        print(f"\n找到 {len(results)} 个商品:")
        print("-"*80)
        print(f"{'编号':<10} {'名称':<15} {'分类':<10} {'进价':<8} {'售价':<8} {'库存':<8} {'供应商':<15}")
        print("-"*80)
        
        for product in results:
            print(f"{product['product_id']:<10} {product['product_name']:<15} "
                  f"{product['category']:<10} {product['purchase_price']:<8} "
                  f"{product['selling_price']:<8} {product['stock_quantity']:<8} "
                  f"{product['supplier']:<15}")
        
        print("-"*80)
    
    def calculate_profit(self):
        print("\n" + "="*50)
        print("利润计算")
        print("="*50)
        
        if not self.products:
            print("当前没有商品数据！")
            return
        
        product_id = self._find_product_by_id()
        if not product_id:
            return
        
        product = self.products[product_id]
        self._display_product(product)
        
        unit_profit = product['selling_price'] - product['purchase_price']
        total_inventory_value = product['stock_quantity'] * product['purchase_price']
        total_potential_profit = product['stock_quantity'] * unit_profit
        
        print("\n利润分析:")
        print(f"  单件进价: {product['purchase_price']}")
        print(f"  单件售价: {product['selling_price']}")
        print(f"  单件利润: {unit_profit}")
        
        if product['purchase_price'] > 0:
            profit_margin = (unit_profit / product['purchase_price']) * 100
            print(f"  利润率: {profit_margin:.2f}%")
        else:
            print("  利润率: 无法计算（进价为0）")
        
        print(f"  库存总价值: {total_inventory_value}")
        print(f"  潜在总利润: {total_potential_profit}")
        
        if product['selling_price'] < product['purchase_price']:
            print(f"\n警告: 售价 ({product['selling_price']}) 低于进价 ({product['purchase_price']})，将导致亏损！")
    
    def statistics(self):
        print("\n" + "="*50)
        print("库存统计")
        print("="*50)
        
        if not self.products:
            print("当前没有商品数据！")
            return
        
        total_products = len(self.products)
        total_stock_quantity = sum(p['stock_quantity'] for p in self.products.values())
        total_inventory_value = sum(
            p['stock_quantity'] * p['purchase_price'] 
            for p in self.products.values()
        )
        total_potential_profit = sum(
            p['stock_quantity'] * (p['selling_price'] - p['purchase_price'])
            for p in self.products.values()
        )
        
        low_stock_products = [
            p for p in self.products.values() 
            if p['stock_quantity'] < self.low_stock_threshold
        ]
        
        print(f"\n库存统计信息:")
        print(f"  商品总数: {total_products} 种")
        print(f"  库存总数量: {total_stock_quantity} 件")
        print(f"  库存总价值: {total_inventory_value:.2f}")
        print(f"  潜在总利润: {total_potential_profit:.2f}")
        print(f"  低库存商品: {len(low_stock_products)} 种")
        
        if low_stock_products:
            print(f"\n低库存商品列表 (预警值: {self.low_stock_threshold}):")
            print("-"*60)
            print(f"{'编号':<10} {'名称':<15} {'库存':<10} {'状态':<10}")
            print("-"*60)
            
            for product in low_stock_products:
                status = "严重不足" if product['stock_quantity'] == 0 else "库存不足"
                print(f"{product['product_id']:<10} {product['product_name']:<15} "
                      f"{product['stock_quantity']:<10} {status:<10}")
            
            print("-"*60)
    
    def view_logs(self):
        print("\n" + "="*50)
        print("操作日志")
        print("="*50)
        
        if not self.stock_logs:
            print("当前没有操作日志！")
            return
        
        print("\n请选择查看方式:")
        print("1. 查看所有日志")
        print("2. 按类型筛选")
        print("3. 按商品编号筛选")
        
        choice = input("\n请输入选项 (1-3): ").strip()
        
        results = []
        
        if choice == '1':
            results = self.stock_logs
        
        elif choice == '2':
            print("\n日志类型:")
            print("1. 新增商品")
            print("2. 修改商品")
            print("3. 删除商品")
            print("4. 入库")
            print("5. 出库")
            
            type_choice = input("\n请输入类型选项 (1-5): ").strip()
            
            type_map = {
                '1': '新增商品',
                '2': '修改商品',
                '3': '删除商品',
                '4': '入库',
                '5': '出库'
            }
            
            if type_choice in type_map:
                log_type = type_map[type_choice]
                results = [log for log in self.stock_logs if log['type'] == log_type]
            else:
                print("错误: 无效的选项！")
                return
        
        elif choice == '3':
            product_id = input("请输入商品编号: ").strip()
            if not product_id:
                print("错误: 商品编号不能为空！")
                return
            
            exact_matches = [log for log in self.stock_logs if log['product_id'] == product_id]
            
            if exact_matches:
                results = exact_matches
            else:
                results = [log for log in self.stock_logs if log['product_id'].lower() == product_id.lower()]
                
                if results:
                    print(f"注意: 找到 {len(results)} 条商品编号大小写不同的匹配记录")
        
        else:
            print("错误: 无效的选项！")
            return
        
        if not results:
            print("\n没有找到匹配的日志。")
            return
        
        print(f"\n找到 {len(results)} 条日志:")
        print("-"*100)
        print(f"{'编号':<6} {'类型':<10} {'商品编号':<12} {'商品名称':<15} "
              f"{'数量':<8} {'时间':<20}")
        print("-"*100)
        
        for log in results:
            print(f"{log['log_id']:<6} {log['type']:<10} {log['product_id']:<12} "
                  f"{log['product_name']:<15} {log['quantity']:<8} {log['timestamp']:<20}")
        
        print("-"*100)
        
        while True:
            view_detail = input("\n是否查看某条日志的详细信息？(输入日志编号查看，输入q退出): ").strip()
            if view_detail.lower() == 'q':
                break
            
            try:
                log_id = int(view_detail)
                log = next((l for l in results if l['log_id'] == log_id), None)
                
                if log:
                    print("\n" + "="*50)
                    print("日志详情")
                    print("="*50)
                    print(f"日志编号: {log['log_id']}")
                    print(f"操作类型: {log['type']}")
                    print(f"商品编号: {log['product_id']}")
                    print(f"商品名称: {log['product_name']}")
                    print(f"操作数量: {log['quantity']}")
                    print(f"操作时间: {log['timestamp']}")
                    print(f"详细信息: {log['details']}")
                    print("="*50)
                else:
                    print(f"错误: 没有找到编号为 {log_id} 的日志。")
            except ValueError:
                print("错误: 请输入有效的日志编号！")
    
    def export_to_csv(self):
        print("\n" + "="*50)
        print("数据导出")
        print("="*50)
        
        if not self.products:
            print("当前没有商品数据可导出！")
            return
        
        default_filename = f"products_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        filename = input(f"请输入导出文件名 (默认: {default_filename}): ").strip()
        
        if not filename:
            filename = default_filename
        
        if not filename.endswith('.csv'):
            filename += '.csv'
        
        if not os.path.isabs(filename):
            filename = os.path.join(self.base_dir, filename)
        
        try:
            with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
                fieldnames = [
                    '商品编号', '商品名称', '分类', '进价', '售价', 
                    '库存数量', '供应商', '单件利润', '创建时间', '更新时间'
                ]
                
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                
                for product in self.products.values():
                    unit_profit = product['selling_price'] - product['purchase_price']
                    writer.writerow({
                        '商品编号': product['product_id'],
                        '商品名称': product['product_name'],
                        '分类': product['category'],
                        '进价': product['purchase_price'],
                        '售价': product['selling_price'],
                        '库存数量': product['stock_quantity'],
                        '供应商': product['supplier'],
                        '单件利润': unit_profit,
                        '创建时间': product['create_time'],
                        '更新时间': product['update_time']
                    })
            
            print(f"\n数据导出成功！")
            print(f"文件保存为: {filename}")
            
            self._add_log(
                "数据导出",
                "N/A",
                "全部商品",
                len(self.products),
                f"导出商品数据到 {filename}"
            )
            
        except IOError as e:
            print(f"\n导出失败: {e}")
    
    def display_menu(self):
        print("\n" + "="*50)
        print("商品库存管理系统")
        print("="*50)
        print("\n功能菜单:")
        print("1. 商品管理")
        print("2. 入库功能")
        print("3. 出库功能")
        print("4. 查询功能")
        print("5. 利润计算")
        print("6. 统计功能")
        print("7. 操作日志")
        print("8. 数据导出")
        print("9. 设置预警值")
        print("0. 退出系统")
        print("="*50)
    
    def product_management_menu(self):
        while True:
            print("\n" + "="*50)
            print("商品管理")
            print("="*50)
            print("1. 新增商品")
            print("2. 修改商品")
            print("3. 删除商品")
            print("4. 查看所有商品")
            print("0. 返回主菜单")
            
            choice = input("\n请输入选项 (0-4): ").strip()
            
            if choice == '1':
                self.add_product()
            elif choice == '2':
                self.modify_product()
            elif choice == '3':
                self.delete_product()
            elif choice == '4':
                self.query_products()
            elif choice == '0':
                break
            else:
                print("错误: 无效的选项，请重新输入！")
    
    def set_low_stock_threshold(self):
        print("\n" + "="*50)
        print("设置库存预警值")
        print("="*50)
        print(f"当前预警值: {self.low_stock_threshold}")
        
        new_threshold = self._get_valid_integer(
            "\n请输入新的预警值: ", min_value=0, allow_zero=False
        )
        
        original_threshold = self.low_stock_threshold
        self.low_stock_threshold = new_threshold
        self.config['low_stock_threshold'] = new_threshold
        
        if self._save_config():
            print(f"\n预警值已设置为: {new_threshold} 并已保存到配置文件")
            self._check_low_stock()
        else:
            self.low_stock_threshold = original_threshold
            self.config['low_stock_threshold'] = original_threshold
            print("\n警告: 配置保存失败，预警值已恢复为原值")
    
    def run(self):
        print("="*50)
        print("欢迎使用商品库存管理系统！")
        print("="*50)
        
        while True:
            self.display_menu()
            choice = input("\n请输入选项 (0-9): ").strip()
            
            try:
                if choice == '1':
                    self.product_management_menu()
                elif choice == '2':
                    self.stock_in()
                elif choice == '3':
                    self.stock_out()
                elif choice == '4':
                    self.query_products()
                elif choice == '5':
                    self.calculate_profit()
                elif choice == '6':
                    self.statistics()
                elif choice == '7':
                    self.view_logs()
                elif choice == '8':
                    self.export_to_csv()
                elif choice == '9':
                    self.set_low_stock_threshold()
                elif choice == '0':
                    print("\n感谢使用，再见！")
                    break
                else:
                    print("错误: 无效的选项，请重新输入！")
            except KeyboardInterrupt:
                print("\n\n操作已取消。")
            except Exception as e:
                print(f"\n发生错误: {e}")
                print("请重试或联系技术支持。")


if __name__ == "__main__":
    system = InventorySystem()
    system.run()
