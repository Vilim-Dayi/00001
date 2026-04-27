import os
import json
import re
from pathlib import Path


INDEX_FILE = "search_index.json"
TEXT_EXTENSIONS = {".txt", ".md", ".py", ".java", ".html", ".css", ".js"}


class FileSearchEngine:
    def __init__(self):
        self.inverted_index = {}
        self.file_content_cache = {}
        self.indexed_folder = None
        self.load_index()

    def load_index(self):
        if os.path.exists(INDEX_FILE):
            try:
                with open(INDEX_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.inverted_index = data.get("inverted_index", {})
                    self.file_content_cache = data.get("file_content_cache", {})
                    self.indexed_folder = data.get("indexed_folder")
                print(f"已加载索引文件: {INDEX_FILE}")
            except (json.JSONDecodeError, UnicodeDecodeError):
                print("索引文件损坏，将创建新索引")
                self.inverted_index = {}
                self.file_content_cache = {}
                self.indexed_folder = None
        else:
            print("未找到现有索引文件")

    def save_index(self):
        data = {
            "inverted_index": self.inverted_index,
            "file_content_cache": self.file_content_cache,
            "indexed_folder": self.indexed_folder
        }
        try:
            with open(INDEX_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            print(f"索引已保存到: {INDEX_FILE}")
        except IOError as e:
            print(f"保存索引失败: {e}")

    def clear_index(self):
        self.inverted_index = {}
        self.file_content_cache = {}
        self.indexed_folder = None
        if os.path.exists(INDEX_FILE):
            os.remove(INDEX_FILE)
        print("索引已清空")

    def is_text_file(self, file_path):
        ext = Path(file_path).suffix.lower()
        return ext in TEXT_EXTENSIONS

    def extract_words(self, text):
        words = re.findall(r'\b\w+\b', text.lower())
        return words

    def get_context(self, file_path, keyword, context_lines=2):
        if file_path not in self.file_content_cache:
            return ""
        
        lines = self.file_content_cache[file_path].get("lines", [])
        keyword_lower = keyword.lower()
        
        matches = []
        for i, line in enumerate(lines):
            if keyword_lower in line.lower():
                start = max(0, i - context_lines)
                end = min(len(lines), i + context_lines + 1)
                context = "\n".join(lines[start:end])
                matches.append(context)
        
        return "\n...\n".join(matches[:3]) if matches else ""

    def build_index(self, folder_path):
        folder_path = Path(folder_path).resolve()
        
        if not folder_path.exists():
            print(f"错误: 路径不存在 - {folder_path}")
            return False
        
        if not folder_path.is_dir():
            print(f"错误: 路径不是文件夹 - {folder_path}")
            return False

        print(f"开始扫描文件夹: {folder_path}")
        print("-" * 50)

        self.inverted_index = {}
        self.file_content_cache = {}
        self.indexed_folder = str(folder_path)
        
        file_count = 0
        for root, dirs, files in os.walk(folder_path):
            for filename in files:
                file_path = Path(root) / filename
                
                if self.is_text_file(file_path):
                    try:
                        with open(file_path, "r", encoding="utf-8") as f:
                            content = f.read()
                        
                        lines = content.split("\n")
                        words = self.extract_words(content)
                        
                        file_path_str = str(file_path)
                        self.file_content_cache[file_path_str] = {
                            "content": content,
                            "lines": lines
                        }
                        
                        word_positions = {}
                        for pos, word in enumerate(words):
                            if word not in word_positions:
                                word_positions[word] = []
                            word_positions[word].append(pos)
                        
                        for word, positions in word_positions.items():
                            if word not in self.inverted_index:
                                self.inverted_index[word] = {}
                            self.inverted_index[word][file_path_str] = {
                                "count": len(positions),
                                "positions": positions
                            }
                        
                        file_count += 1
                        print(f"已索引: {file_path}")
                    except (UnicodeDecodeError, IOError):
                        print(f"跳过: {file_path} (无法读取)")
                    except Exception as e:
                        print(f"错误: {file_path} - {e}")

        print("-" * 50)
        print(f"索引完成！共处理 {file_count} 个文件")
        
        self.save_index()
        return True

    def rebuild_index(self):
        if not self.indexed_folder:
            print("没有已索引的文件夹，请先建立索引")
            return False
        
        folder_path = self.indexed_folder
        self.clear_index()
        return self.build_index(folder_path)

    def search(self, keywords, sort_by_count=True):
        if not self.inverted_index:
            print("没有可用的索引，请先建立索引")
            return []

        keyword_list = [k.strip().lower() for k in keywords.split() if k.strip()]
        
        if not keyword_list:
            print("请输入有效的关键词")
            return []

        results = {}
        
        for keyword in keyword_list:
            if keyword in self.inverted_index:
                for file_path, info in self.inverted_index[keyword].items():
                    if file_path not in results:
                        results[file_path] = {
                            "file_path": file_path,
                            "total_count": 0,
                            "keywords_hit": {},
                            "contexts": {}
                        }
                    results[file_path]["total_count"] += info["count"]
                    results[file_path]["keywords_hit"][keyword] = info["count"]
                    results[file_path]["contexts"][keyword] = self.get_context(file_path, keyword)

        result_list = list(results.values())
        
        if sort_by_count:
            result_list.sort(key=lambda x: x["total_count"], reverse=True)

        return result_list


def print_menu():
    print("\n" + "=" * 50)
    print("本地文件搜索引擎")
    print("=" * 50)
    print("1. 建立索引（输入文件夹路径）")
    print("2. 搜索关键词")
    print("3. 重新建立索引")
    print("4. 清空索引")
    print("5. 查看索引状态")
    print("0. 退出程序")
    print("=" * 50)


def print_search_results(results, keywords):
    if not results:
        print("\n未找到包含关键词的文件")
        return

    print(f"\n共找到 {len(results)} 个文件包含关键词: {keywords}")
    print("-" * 60)

    for i, result in enumerate(results, 1):
        print(f"\n[{i}] 文件路径: {result['file_path']}")
        print(f"    命中次数: {result['total_count']}")
        print("    关键词分布:")
        for keyword, count in result["keywords_hit"].items():
            print(f"      - {keyword}: {count} 次")
        
        print("\n    命中内容上下文:")
        for keyword, context in result["contexts"].items():
            if context:
                print(f"\n    【关键词: {keyword}】")
                for line in context.split("\n"):
                    print(f"    {line}")
        
        print("-" * 60)


def print_index_status(engine):
    print("\n" + "=" * 50)
    print("索引状态")
    print("=" * 50)
    print(f"已索引文件夹: {engine.indexed_folder or '无'}")
    print(f"索引文件数量: {len(engine.file_content_cache)}")
    print(f"索引单词数量: {len(engine.inverted_index)}")
    print(f"索引文件位置: {os.path.abspath(INDEX_FILE) if os.path.exists(INDEX_FILE) else '未生成'}")
    print("=" * 50)


def main():
    engine = FileSearchEngine()
    
    while True:
        print_menu()
        choice = input("请选择操作 (0-5): ").strip()
        
        if choice == "0":
            print("\n感谢使用，再见！")
            break
        
        elif choice == "1":
            folder_path = input("\n请输入要索引的文件夹路径: ").strip()
            if folder_path:
                engine.build_index(folder_path)
            else:
                print("路径不能为空")
        
        elif choice == "2":
            if not engine.inverted_index:
                print("\n没有可用的索引，请先选择菜单 1 建立索引")
                continue
            
            keywords = input("\n请输入搜索关键词（多个关键词用空格分隔）: ").strip()
            if keywords:
                sort_choice = input("是否按命中次数排序？(y/n，默认y): ").strip().lower()
                sort_by_count = sort_choice != "n"
                
                results = engine.search(keywords, sort_by_count)
                print_search_results(results, keywords)
            else:
                print("关键词不能为空")
        
        elif choice == "3":
            engine.rebuild_index()
        
        elif choice == "4":
            confirm = input("\n确定要清空所有索引吗？(y/n): ").strip().lower()
            if confirm == "y":
                engine.clear_index()
            else:
                print("操作已取消")
        
        elif choice == "5":
            print_index_status(engine)
        
        else:
            print("\n无效的选择，请重新输入")


if __name__ == "__main__":
    main()
