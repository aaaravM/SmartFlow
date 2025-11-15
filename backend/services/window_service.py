import psutil
import time
from threading import Thread
import sys

if sys.platform == 'win32':
    import win32gui
    import win32process
elif sys.platform == 'darwin':
    from AppKit import NSWorkspace
elif sys.platform == 'linux':
    import subprocess

class WindowService:
    """Monitor active window and process"""
    
    def __init__(self):
        self.current_window = None
        self.current_process = None
        self.running = False
        self.monitor_thread = None
    
    def start(self):
        """Start monitoring"""
        self.running = True
        self.monitor_thread = Thread(target=self._monitor_loop, daemon=True)
        self.monitor_thread.start()
        print("✓ Window service started")
    
    def stop(self):
        """Stop monitoring"""
        self.running = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=2)
        print("✓ Window service stopped")
    
    def get_active_window_info(self):
        """Get information about the active window"""
        try:
            if sys.platform == 'win32':
                return self._get_active_window_windows()
            elif sys.platform == 'darwin':
                return self._get_active_window_macos()
            elif sys.platform == 'linux':
                return self._get_active_window_linux()
        except Exception as e:
            print(f"Error getting window info: {e}")
            return None
    
    def _get_active_window_windows(self):
        """Windows implementation"""
        try:
            hwnd = win32gui.GetForegroundWindow()
            window_title = win32gui.GetWindowText(hwnd)
            
            _, pid = win32process.GetWindowThreadProcessId(hwnd)
            process = psutil.Process(pid)
            process_name = process.name()
            
            return {
                'title': window_title,
                'process': process_name,
                'pid': pid
            }
        except:
            return None
    
    def _get_active_window_macos(self):
        """macOS implementation"""
        try:
            workspace = NSWorkspace.sharedWorkspace()
            active_app = workspace.activeApplication()
            
            return {
                'title': active_app.get('NSApplicationName', ''),
                'process': active_app.get('NSApplicationName', ''),
                'pid': active_app.get('NSApplicationProcessIdentifier', 0)
            }
        except:
            return None
    
    def _get_active_window_linux(self):
        """Linux implementation"""
        try:
            result = subprocess.run(
                ['xdotool', 'getactivewindow', 'getwindowname'],
                capture_output=True, text=True, timeout=1
            )
            window_title = result.stdout.strip()
            
            result_pid = subprocess.run(
                ['xdotool', 'getactivewindow', 'getwindowpid'],
                capture_output=True, text=True, timeout=1
            )
            pid = int(result_pid.stdout.strip())
            
            process = psutil.Process(pid)
            process_name = process.name()
            
            return {
                'title': window_title,
                'process': process_name,
                'pid': pid
            }
        except:
            return None
    
    def _monitor_loop(self):
        """Main monitoring loop"""
        while self.running:
            try:
                window_info = self.get_active_window_info()
                
                if window_info:
                    self.current_window = window_info['title']
                    self.current_process = window_info['process']
                
                time.sleep(0.5)
                
            except Exception as e:
                print(f"Window service error: {e}")
                time.sleep(1)