import pyperclip
import time
from threading import Thread
from typing import Callable, Optional

class ClipboardService:
    """Monitor clipboard for changes"""
    
    def __init__(self, callback: Optional[Callable] = None):
        self.callback = callback
        self.running = False
        self.last_content = ""
        self.monitor_thread = None
    
    def start(self):
        """Start monitoring clipboard"""
        self.running = True
        self.monitor_thread = Thread(target=self._monitor_loop, daemon=True)
        self.monitor_thread.start()
        print("✓ Clipboard service started")
    
    def stop(self):
        """Stop monitoring"""
        self.running = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=2)
        print("✓ Clipboard service stopped")
    
    def _monitor_loop(self):
        """Main monitoring loop"""
        while self.running:
            try:
                current_content = pyperclip.paste()
                
                if current_content != self.last_content:
                    self.last_content = current_content
                    
                    if self.callback and current_content:
                        self.callback(current_content)
                
                time.sleep(0.5)
                
            except Exception as e:
                print(f"Clipboard service error: {e}")
                time.sleep(1)
    
    def set_clipboard(self, content: str) -> bool:
        """Set clipboard content"""
        try:
            pyperclip.copy(content)
            self.last_content = content
            return True
        except Exception as e:
            print(f"Error setting clipboard: {e}")
            return False