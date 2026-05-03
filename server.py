import http.server
import socketserver
import os
import webbrowser
import argparse
import shutil
import sys
from threading import Timer
from datetime import datetime

class ServerConfig:
    def __init__(self):
        self.port = 9008
        self.directory = "d:\\myblog\\SakuraNav"
        self.open_browser = True
        self.clear_cache = False
        self.verbose = False

class MyHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, directory=None, **kwargs):
        super().__init__(*args, directory=directory, **kwargs)
    
    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
        self.send_header('Pragma', 'no-cache')
        self.send_header('Expires', '0')
        super().end_headers()
    
    def log_message(self, format, *args):
        if self.server.verbose:
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            print(f"[{timestamp}] {format % args}")

def clear_browser_cache():
    """清除浏览器缓存（Python缓存目录）"""
    cache_dirs = [
        os.path.expanduser("~\\AppData\\Local\\Microsoft\\Windows\\INetCache"),
        os.path.expanduser("~\\AppData\\Local\\Google\\Chrome\\User Data\\Default\\Cache"),
        os.path.expanduser("~\\AppData\\Local\\Microsoft\\Edge\\User Data\\Default\\Cache"),
        os.path.expanduser("~\\AppData\\Local\\Mozilla\\Firefox\\Profiles"),
    ]
    
    cleared_count = 0
    for cache_dir in cache_dirs:
        if os.path.exists(cache_dir):
            try:
                shutil.rmtree(cache_dir)
                print(f"✓ 已清除缓存: {cache_dir}")
                cleared_count += 1
            except Exception as e:
                print(f"✗ 清除缓存失败 {cache_dir}: {e}")
    
    if cleared_count == 0:
        print("未找到浏览器缓存目录")
    else:
        print(f"\n共清除 {cleared_count} 个缓存目录")

def clear_python_cache():
    """清除Python缓存"""
    cache_patterns = ['__pycache__', '*.pyc', '*.pyo']
    cleared_files = 0
    
    for root, dirs, files in os.walk('.'):
        dirs[:] = [d for d in dirs if d not in ['node_modules', '.git', 'venv', 'env']]
        
        for pattern in cache_patterns:
            if pattern == '__pycache__':
                if pattern in dirs:
                    cache_path = os.path.join(root, pattern)
                    try:
                        shutil.rmtree(cache_path)
                        print(f"✓ 已清除: {cache_path}")
                        cleared_files += 1
                    except Exception as e:
                        print(f"✗ 清除失败 {cache_path}: {e}")
            else:
                for file in files:
                    if file.endswith(pattern.replace('*', '')):
                        file_path = os.path.join(root, file)
                        try:
                            os.remove(file_path)
                            print(f"✓ 已清除: {file_path}")
                            cleared_files += 1
                        except Exception as e:
                            print(f"✗ 清除失败 {file_path}: {e}")
    
    if cleared_files == 0:
        print("未找到Python缓存文件")
    else:
        print(f"\n共清除 {cleared_files} 个缓存文件")

def clear_all_cache(config):
    """清除所有缓存"""
    print("\n" + "="*50)
    print("开始清除缓存...")
    print("="*50 + "\n")
    
    print("1. 清除浏览器缓存...")
    clear_browser_cache()
    
    print("\n2. 清除Python缓存...")
    os.chdir(config.directory)
    clear_python_cache()
    
    print("\n" + "="*50)
    print("缓存清除完成！")
    print("="*50 + "\n")

def start_server(config):
    """启动HTTP服务器"""
    try:
        os.chdir(config.directory)
        handler = MyHTTPRequestHandler
        handler.verbose = config.verbose
        
        with socketserver.TCPServer(("", config.port), handler) as httpd:
            httpd.directory = config.directory
            httpd.verbose = config.verbose
            
            print("\n" + "="*50)
            print("HTTP服务器启动成功")
            print("="*50)
            print(f"访问地址: http://localhost:{config.port}")
            print(f"工作目录: {config.directory}")
            print(f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            print("="*50)
            print("按 Ctrl+C 停止服务器\n")
            
            if config.open_browser:
                open_browser(config.port)
            
            httpd.serve_forever()
            
    except OSError as e:
        print(f"\n错误: 端口 {config.port} 已被占用！")
        print(f"请尝试使用其他端口: python server.py --port 9009")
        sys.exit(1)

def open_browser(port):
    """在浏览器中打开网页"""
    url = f"http://localhost:{port}"
    print(f"正在打开浏览器: {url}")
    Timer(1, webbrowser.open, args=[url]).start()

def parse_arguments():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(
        description='SakuraNav HTTP服务器',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
示例:
  python server.py                    # 默认启动（端口9008）
  python server.py --port 8080        # 指定端口
  python server.py --no-browser         # 不自动打开浏览器
  python server.py --clear-cache       # 清除缓存后启动
  python server.py --verbose            # 显示详细日志
        '''
    )
    
    parser.add_argument('-p', '--port', type=int, default=9008,
                      help='指定端口号（默认：9008）')
    parser.add_argument('-d', '--directory', type=str, 
                      default="d:\\myblog\\SakuraNav",
                      help='指定工作目录')
    parser.add_argument('--no-browser', action='store_true',
                      help='不自动打开浏览器')
    parser.add_argument('--clear-cache', action='store_true',
                      help='清除缓存后启动')
    parser.add_argument('--clear-browser', action='store_true',
                      help='仅清除浏览器缓存')
    parser.add_argument('--clear-python', action='store_true',
                      help='仅清除Python缓存')
    parser.add_argument('-v', '--verbose', action='store_true',
                      help='显示详细日志')
    
    return parser.parse_args()

def main():
    args = parse_arguments()
    config = ServerConfig()
    
    config.port = args.port
    config.directory = args.directory
    config.open_browser = not args.no_browser
    config.verbose = args.verbose
    
    if args.clear_cache:
        clear_all_cache(config)
    elif args.clear_browser:
        print("\n清除浏览器缓存...")
        clear_browser_cache()
        print("\n缓存清除完成！\n")
        return
    elif args.clear_python:
        print("\n清除Python缓存...")
        os.chdir(config.directory)
        clear_python_cache()
        print("\n缓存清除完成！\n")
        return
    
    try:
        start_server(config)
    except KeyboardInterrupt:
        print("\n" + "="*50)
        print("服务器已停止")
        print("="*50)

if __name__ == "__main__":
    main()
