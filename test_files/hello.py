def hello():
    print("Hello, World!")
    # Python 函数示例
    return "greeting"

def search_keyword(keyword, text):
    # 简单的搜索函数
    if keyword in text:
        return True
    return False

if __name__ == "__main__":
    hello()
