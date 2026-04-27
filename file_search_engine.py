import os
import json
import re
import tempfile
import stat
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple


TEXT_EXTENSIONS = {".txt", ".md", ".py", ".java", ".html", ".css", ".js"}


def get_index_file_path() -> str:
    script_dir = Path(__file__).resolve().parent
    return str(script_dir / "search_index.json")


def validate_inverted_index(data: Any) -> Tuple[bool, Dict[str, Dict[str, Dict[str, Any]]]]:
    if not isinstance(data, dict):
        return False, {}
    
    validated = {}
    for word, files_dict in data.items():
        if not isinstance(word, str) or not isinstance(files_dict, dict):
            continue
        
        validated_files = {}
        for file_path, info in files_dict.items():
            if not isinstance(file_path, str) or not isinstance(info, dict):
                continue
            
            if "count" not in info or not isinstance(info["count"], int):
                continue
            
            if "positions" not in info or not isinstance(info["positions"], list):
                continue
            
            validated_files[file_path] = {
                "count": info["count"],
                "positions": info["positions"]
            }
        
        if validated_files:
            validated[word] = validated_files
    
    return True, validated


def validate_file_info(data: Any) -> Tuple[bool, Dict[str, Dict[str, Any]]]:
    if not isinstance(data, dict):
        return False, {}
    
    validated = {}
    for file_path, info in data.items():
        if not isinstance(file_path, str) or not isinstance(info, dict):
            continue
        
        validated_info = {
            "size": info.get("size", 0) if isinstance(info.get("size"), int) else 0,
            "modified_time": info.get("modified_time", 0) if isinstance(info.get("modified_time"), (int, float)) else 0
        }
        validated[file_path] = validated_info
    
    return True, validated


def safe_read_file(file_path: str, encoding: str = "utf-8") -> Optional[str]:
    try:
        with open(file_path, "r", encoding=encoding) as f:
            return f.read()
    except (UnicodeDecodeError, IOError, OSError, PermissionError):
        return None


def safe_read_lines(file_path: str, encoding: str = "utf-8") -> Optional[List[str]]:
    content = safe_read_file(file_path, encoding)
    if content is None:
        return None
    return content.split("\n")


def atomic_write_json(file_path: str, data: Any, encoding: str = "utf-8") -> bool:
    dir_path = Path(file_path).parent
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding=encoding,
            dir=dir_path,
            prefix=f".{Path(file_path).name}.",
            suffix=".tmp",
            delete=False
        ) as tmp_file:
            json.dump(data, tmp_file, ensure_ascii=False, indent=2)
            tmp_path = tmp_file.name
        
        try:
            original_stat = os.stat(file_path)
            os.replace(tmp_path, file_path)
            try:
                os.chmod(file_path, stat.S_IMODE(original_stat.st_mode))
            except OSError:
                pass
        except OSError:
            try:
                os.replace(tmp_path, file_path)
            except OSError:
                try:
                    os.remove(tmp_path)
                except OSError:
                    pass
                return False
        
        return True
    except (IOError, OSError, TypeError, ValueError, PermissionError):
        return False


class FileSearchEngine:
    def __init__(self):
        self.inverted_index: Dict[str, Dict[str, Dict[str, Any]]] = {}
        self.file_info: Dict[str, Dict[str, Any]] = {}
        self.indexed_folder: Optional[str] = None
        self._index_file_path: str = get_index_file_path()
        self._load_index()

    def _load_index(self) -> None:
        try:
            with open(self._index_file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except FileNotFoundError:
            print("未找到现有索引文件")
            return
        except (json.JSONDecodeError, UnicodeDecodeError, IOError, OSError, PermissionError) as e:
            print(f"索引文件加载失败: {e}，将创建新索引")
            self.inverted_index = {}
            self.file_info = {}
            self.indexed_folder = None
            return

        ok, inverted_index = validate_inverted_index(data.get("inverted_index", {}))
        if not ok:
            print("警告: 倒排索引数据格式不正确，已重置")
        
        ok, file_info = validate_file_info(data.get("file_info", {}))
        if not ok:
            print("警告: 文件信息数据格式不正确，已重置")

        indexed_folder = data.get("indexed_folder")
        if indexed_folder is not None and not isinstance(indexed_folder, str):
            print("警告: 已索引文件夹路径格式不正确")
            indexed_folder = None

        self.inverted_index = inverted_index
        self.file_info = file_info
        self.indexed_folder = indexed_folder
        
        print(f"已加载索引文件: {self._index_file_path}")

    def save_index(self) -> bool:
        data = {
            "inverted_index": self.inverted_index,
            "file_info": self.file_info,
            "indexed_folder": self.indexed_folder,
            "version": "1.0"
        }
        
        if atomic_write_json(self._index_file_path, data):
            print(f"索引已保存到: {self._index_file_path}")
            return True
        else:
            print("保存索引失败")
            return False

    def clear_index(self) -> None:
        self.inverted_index = {}
        self.file_info = {}
        self.indexed_folder = None
        
        try:
            os.remove(self._index_file_path)
        except FileNotFoundError:
            pass
        except (IOError, OSError, PermissionError) as e:
            print(f"删除索引文件时警告: {e}")
        
        print("索引已清空")

    def is_text_file(self, file_path: Path) -> bool:
        return file_path.suffix.lower() in TEXT_EXTENSIONS

    def extract_words(self, text: str) -> List[str]:
        words = re.findall(r'\b\w+\b', text.lower())
        return words

    def get_context(
        self, 
        file_path: str, 
        keyword: str, 
        context_lines: int = 2,
        max_matches: int = 3
    ) -> str:
        lines = safe_read_lines(file_path)
        if lines is None:
            return f"[文件无法读取: {file_path}]"

        keyword_lower = keyword.lower()
        matches: List[str] = []
        
        for i, line in enumerate(lines):
            if keyword_lower in line.lower():
                start = max(0, i - context_lines)
                end = min(len(lines), i + context_lines + 1)
                context = "\n".join(lines[start:end])
                matches.append(context)
                
                if len(matches) >= max_matches:
                    break

        return "\n...\n".join(matches) if matches else ""

    def build_index(self, folder_path: str) -> bool:
        try:
            folder_path = Path(folder_path).resolve()
        except (OSError, ValueError) as e:
            print(f"错误: 无效的路径 - {e}")
            return False

        if not folder_path.exists():
            print(f"错误: 路径不存在 - {folder_path}")
            return False
        
        if not folder_path.is_dir():
            print(f"错误: 路径不是文件夹 - {folder_path}")
            return False

        print(f"开始扫描文件夹: {folder_path}")
        print("-" * 50)

        self.inverted_index = {}
        self.file_info = {}
        self.indexed_folder = str(folder_path)
        
        file_count = 0
        for root, dirs, files in os.walk(folder_path):
            for filename in files:
                file_path = Path(root) / filename
                
                if self.is_text_file(file_path):
                    content = safe_read_file(str(file_path))
                    if content is None:
                        print(f"跳过: {file_path} (无法读取)")
                        continue
                    
                    try:
                        stat_info = file_path.stat()
                    except (OSError, IOError):
                        stat_info = None
                    
                    lines = content.split("\n")
                    words = self.extract_words(content)
                    
                    file_path_str = str(file_path)
                    self.file_info[file_path_str] = {
                        "size": stat_info.st_size if stat_info else 0,
                        "modified_time": stat_info.st_mtime if stat_info else 0
                    }
                    
                    word_positions: Dict[str, List[int]] = {}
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

        print("-" * 50)
        print(f"索引完成！共处理 {file_count} 个文件")
        
        if file_count > 0:
            self.save_index()
        
        return True

    def rebuild_index(self) -> bool:
        if not self.indexed_folder:
            print("没有已索引的文件夹，请先建立索引")
            return False
        
        folder_path = self.indexed_folder
        self.clear_index()
        return self.build_index(folder_path)

    def search(
        self, 
        keywords: str, 
        sort_by_count: bool = True,
        require_all_keywords: bool = False
    ) -> List[Dict[str, Any]]:
        if not self.inverted_index:
            print("没有可用的索引，请先建立索引")
            return []

        keyword_list = [k.strip().lower() for k in keywords.split() if k.strip()]
        
        if not keyword_list:
            print("请输入有效的关键词")
            return []

        results: Dict[str, Dict[str, Any]] = {}
        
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

        if require_all_keywords:
            results = {
                fp: data for fp, data in results.items()
                if len(data["keywords_hit"]) == len(keyword_list)
            }

        result_list = list(results.values())
        
        if sort_by_count:
            result_list.sort(key=lambda x: x["total_count"], reverse=True)

        return result_list

    def get_index_status(self) -> Dict[str, Any]:
        return {
            "indexed_folder": self.indexed_folder,
            "index_file_path": self._index_file_path,
            "index_file_exists": os.path.exists(self._index_file_path),
            "index_file_size": os.path.getsize(self._index_file_path) if os.path.exists(self._index_file_path) else 0,
            "file_count": len(self.file_info),
            "word_count": len(self.inverted_index)
        }


def print_menu() -> None:
    print("\n" + "=" * 50)
    print("本地文件搜索引擎 v1.0")
    print("=" * 50)
    print("1. 建立索引（输入文件夹路径）")
    print("2. 搜索关键词")
    print("3. 重新建立索引")
    print("4. 清空索引")
    print("5. 查看索引状态")
    print("0. 退出程序")
    print("=" * 50)


def print_search_results(results: List[Dict[str, Any]], keywords: str) -> None:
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


def print_index_status(status: Dict[str, Any]) -> None:
    print("\n" + "=" * 50)
    print("索引状态")
    print("=" * 50)
    print(f"已索引文件夹: {status['indexed_folder'] or '无'}")
    print(f"索引文件路径: {status['index_file_path']}")
    print(f"索引文件状态: {'存在' if status['index_file_exists'] else '不存在'}")
    if status["index_file_exists"]:
        size_mb = status["index_file_size"] / 1024 / 1024
        print(f"索引文件大小: {status['index_file_size']} 字节 ({size_mb:.2f} MB)")
    print(f"已索引文件数: {status['file_count']}")
    print(f"索引单词数: {status['word_count']}")
    print("=" * 50)


def main() -> None:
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
                
                require_all = input("是否需要包含所有关键词？(y/n，默认n): ").strip().lower()
                require_all_keywords = require_all == "y"
                
                results = engine.search(keywords, sort_by_count, require_all_keywords)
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
            status = engine.get_index_status()
            print_index_status(status)
        
        else:
            print("\n无效的选择，请重新输入")


if __name__ == "__main__":
    main()
