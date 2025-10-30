import sys
import subprocess
import time
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

class AppRestarter(FileSystemEventHandler):
    def __init__(self):
        self.process = None
        self.restart_app()
    
    def restart_app(self):
        """Restart the app"""
        if self.process:
            print("⏹️  Stopping app...")
            self.process.terminate()
            time.sleep(0.5)
        
        print("🚀 Starting app...")
        self.process = subprocess.Popen([sys.executable, "main.py"])
    
    def on_modified(self, event):
        """When a file changes"""
        if event.src_path.endswith('.py'):
            print(f"\n📝 File changed: {event.src_path}")
            print("🔄 Restarting app...\n")
            time.sleep(0.3)
            self.restart_app()

if __name__ == "__main__":
    print("👀 Watching for changes...")
    print("Press Ctrl+C to stop\n")
    
    handler = AppRestarter()
    observer = Observer()
    observer.schedule(handler, ".", recursive=False)
    observer.start()
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n⏹️  Stopping...")
        observer.stop()
        if handler.process:
            handler.process.terminate()
    
    observer.join()
