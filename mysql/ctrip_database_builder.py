#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
携程旅行数据数据库构建脚本
使用 pymysql + SQLAlchemy 执行SQL文件
"""

import pymysql
from pymysql import Error
import sqlalchemy
from sqlalchemy import create_engine, text
import time
import os
import sys
from pathlib import Path


class CtripDatabaseBuilder:
    def __init__(self, host='localhost', port=3306, user='root', 
                 password='123456', database='ctrip_recommend'):
        """
        初始化数据库连接参数
        
        需要更改的参数：
        - host: localhost
        - port: 3306
        - user: root
        - password: 123456
        - database: ctrip_recommend
        """
        self.host = host
        self.port = port
        self.user = user
        self.password = password
        self.database = database
        self.connection = None
        self.engine = None
        
    def test_connection(self):
        """
        测试MySQL连接（不指定数据库）
        """
        try:
            conn = pymysql.connect(
                host=self.host,
                port=self.port,
                user=self.user,
                password=self.password,
                charset='utf8mb4'
            )
            conn.close()
            print(f"✅ 成功连接到MySQL服务器 ({self.host}:{self.port})")
            return True
        except Error as e:
            print(f"❌ 连接失败: {e}")
            print("请检查：")
            print("  1. MySQL服务是否正在运行")
            print("  2. 用户名/密码是否正确")
            print("  3. 是否有远程访问权限（如果是远程主机）")
            return False
    
    def create_database(self):
        """
        创建数据库（如果不存在）
        """
        try:
            # 先连接到MySQL（不指定数据库）
            conn = pymysql.connect(
                host=self.host,
                port=self.port,
                user=self.user,
                password=self.password,
                charset='utf8mb4'
            )
            cursor = conn.cursor()
            
            # 创建数据库
            cursor.execute(f"""
                CREATE DATABASE IF NOT EXISTS {self.database} 
                CHARACTER SET utf8mb4 
                COLLATE utf8mb4_unicode_ci
            """)
            print(f"✅ 数据库 '{self.database}' 已创建或已存在")
            
            cursor.close()
            conn.close()
            return True
            
        except Error as e:
            print(f"❌ 创建数据库失败: {e}")
            return False
    
    def execute_sql_file(self, sql_file_path):
        """
        执行SQL文件
        """
        try:
            # 检查文件是否存在
            if not os.path.exists(sql_file_path):
                print(f"❌ SQL文件不存在: {sql_file_path}")
                return False
            
            print(f"📖 正在读取SQL文件: {os.path.basename(sql_file_path)}")
            
            # 使用SQLAlchemy创建引擎
            connection_str = f"mysql+pymysql://{self.user}:{self.password}@{self.host}:{self.port}/{self.database}"
            self.engine = create_engine(
                connection_str,
                echo=False,  # 设为True可查看所有SQL语句
                pool_pre_ping=True,
                connect_args={'charset': 'utf8mb4'}
            )
            
            # 获取文件大小
            file_size = os.path.getsize(sql_file_path) / 1024 / 1024  # MB
            print(f"📊 文件大小: {file_size:.2f} MB")
            
            # 读取SQL文件
            with open(sql_file_path, 'r', encoding='utf-8') as f:
                sql_content = f.read()
            
            # 分割SQL语句
            # 注意：简单的分号分割，可能不适用于所有情况
            statements = []
            current = ""
            
            for line in sql_content.split('\n'):
                # 跳过空行和注释
                stripped = line.strip()
                if not stripped or stripped.startswith('--'):
                    continue
                
                current += line + '\n'
                
                # 如果行以分号结束，且不在字符串内
                if stripped.endswith(';'):
                    statements.append(current.strip())
                    current = ""
            
            # 如果有剩余的SQL
            if current.strip():
                statements.append(current.strip())
            
            print(f"📊 找到 {len(statements)} 条SQL语句")
            
            # 连接到数据库
            self.connection = self.engine.connect()
            
            # 执行所有SQL语句
            total = len(statements)
            success_count = 0
            error_count = 0
            
            print("🔄 开始执行SQL语句...")
            print("-" * 50)
            
            start_time = time.time()
            
            for i, statement in enumerate(statements, 1):
                try:
                    # 显示进度
                    if i % 5 == 0 or i == total:
                        progress = i / total * 100
                        print(f"进度: {i}/{total} ({progress:.1f}%)")
                    
                    # 执行SQL语句
                    if statement.strip():  # 确保不是空语句
                        self.connection.execute(text(statement))
                        success_count += 1
                        
                except Exception as e:
                    error_count += 1
                    # 只显示错误摘要，不打断执行
                    if error_count <= 5:  # 最多显示5个错误
                        print(f"⚠️  语句 {i} 执行失败: {str(e)[:100]}...")
                        # 显示有问题的SQL片段
                        print(f"   SQL片段: {statement[:100]}...")
                    
                    # 继续执行下一条语句
                    continue
            
            # 提交事务
            self.connection.commit()
            
            end_time = time.time()
            elapsed = end_time - start_time
            
            print("-" * 50)
            print(f"✅ SQL执行完成!")
            print(f"   成功: {success_count} 条")
            print(f"   失败: {error_count} 条")
            print(f"   耗时: {elapsed:.2f} 秒")
            
            return True
            
        except Exception as e:
            print(f"❌ 执行SQL文件失败: {e}")
            if self.connection:
                self.connection.rollback()
            return False
    
    def verify_tables(self):
        """
        验证表和基本数据
        """
        try:
            # 使用SQLAlchemy查询表信息
            from sqlalchemy import inspect
            
            inspector = inspect(self.engine)
            tables = inspector.get_table_names()
            
            print(f"\n📋 数据库 '{self.database}' 中的表:")
            print("-" * 40)
            
            for table in tables:
                # 查询记录数
                result = self.connection.execute(text(f"SELECT COUNT(*) FROM {table}"))
                count = result.fetchone()[0]
                
                # 查询表结构
                columns = inspector.get_columns(table)
                column_names = [col['name'] for col in columns[:3]]  # 只显示前3个字段
                
                print(f"📊 {table}:")
                print(f"   记录数: {count:,}")
                print(f"   字段示例: {', '.join(column_names)}...")
                print()
            
            return True
            
        except Exception as e:
            print(f"❌ 验证表失败: {e}")
            return False
    
    def close(self):
        """
        关闭连接
        """
        if self.connection:
            self.connection.close()
        if self.engine:
            self.engine.dispose()
        print("🔒 数据库连接已关闭")
    
    def run(self, sql_file_path):
        """
        主执行流程
        """
        print("=" * 60)
        print("携程旅行数据库构建脚本 (使用 pymysql + SQLAlchemy)")
        print("=" * 60)
        
        overall_start = time.time()
        
        try:
            # 步骤1: 测试连接
            print("\n🔌 步骤1: 测试MySQL连接")
            if not self.test_connection():
                return False
            
            # 步骤2: 创建数据库
            print("\n🗃️  步骤2: 创建数据库")
            if not self.create_database():
                return False
            
            # 步骤3: 执行SQL文件
            print(f"\n⚡ 步骤3: 执行SQL文件")
            print(f"   文件: {os.path.basename(sql_file_path)}")
            if not self.execute_sql_file(sql_file_path):
                return False
            
            # 步骤4: 验证结果
            print("\n✅ 步骤4: 验证构建结果")
            self.verify_tables()
            
            # 完成
            overall_end = time.time()
            print("\n" + "=" * 60)
            print(f"🎉 数据库构建完成!")
            print(f"⏱️  总耗时: {overall_end - overall_start:.2f} 秒")
            print(f"💾 数据库: {self.database}")
            print(f"🌐 主机: {self.host}:{self.port}")
            print("=" * 60)
            
            return True
            
        except KeyboardInterrupt:
            print("\n⚠️  用户中断执行")
            return False
        except Exception as e:
            print(f"\n❌ 执行过程中出现错误: {e}")
            return False
        finally:
            self.close()


def get_user_input():
    """
    获取用户输入配置
    """
    print("\n请配置数据库连接信息 (按Enter使用默认值):")
    
    host = input(f"MySQL主机地址 [localhost]: ") or "localhost"
    port = input(f"MySQL端口 [3306]: ") or "3306"
    user = input(f"MySQL用户名 [root]: ") or "root"
    password = input(f"MySQL密码 (必须输入): ")
    
    if not password:
        print("❌ 密码不能为空!")
        return None
    
    database = input(f"数据库名 [ctrip_travel]: ") or "ctrip_travel"
    
    return {
        'host': host,
        'port': int(port),
        'user': user,
        'password': password,
        'database': database
    }


def main():
    """
    主函数
    """
    # 检查SQL文件是否存在
    sql_file = 'ctrip_data_20251221_000053.sql'
    
    if not os.path.exists(sql_file):
        print(f"❌ 错误: 找不到SQL文件 '{sql_file}'")
        print("请确保SQL文件与脚本在同一目录下")
        return
    
    # 获取用户配置
    print("欢迎使用携程旅行数据库构建工具")
    print("-" * 40)
    
    config = get_user_input()
    if not config:
        return
    
    # 确认配置
    print(f"\n📋 配置确认:")
    print(f"  主机: {config['host']}:{config['port']}")
    print(f"  用户: {config['user']}")
    print(f"  数据库: {config['database']}")
    print(f"  SQL文件: {sql_file}")
    
    confirm = input("\n是否开始构建数据库? (y/N): ").lower()
    if confirm != 'y':
        print("操作已取消")
        return
    
    # 创建构建器并执行
    builder = CtripDatabaseBuilder(**config)
    success = builder.run(sql_file)
    
    if success:
        print("\n✨ 操作完成！你现在可以:")
        print("   1. 使用MySQL客户端连接数据库")
        print(f"   2. 查询数据: SELECT * FROM sights LIMIT 5;")
        print(f"   3. 查询评论: SELECT * FROM reviews LIMIT 5;")
    else:
        print("\n❌ 构建失败，请检查错误信息")


if __name__ == "__main__":
    try:
        main()
        input("\n按Enter键退出...")
    except KeyboardInterrupt:
        print("\n\n操作已取消")