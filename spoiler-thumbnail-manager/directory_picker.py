import subprocess
import sys
import os

class DirectoryPicker:
    def __init__(self):
        self.platform = sys.platform
    
    def pick_directory(self):
        """Open a native directory picker dialog and return the selected path."""
        if self.platform == 'darwin':  # macOS
            return self._pick_directory_macos()
        elif self.platform == 'win32':  # Windows
            return self._pick_directory_windows()
        else:  # Linux and others
            return self._pick_directory_linux()
    
    def _pick_directory_macos(self):
        """Use tkinter for macOS directory picker (more reliable than AppleScript)."""
        try:
            import tkinter as tk
            from tkinter import filedialog
            
            # Create root window and hide it
            root = tk.Tk()
            root.withdraw()
            root.attributes('-topmost', True)  # Bring to front
            
            # Show directory picker
            directory = filedialog.askdirectory(
                title="Select folder containing video files",
                mustexist=True
            )
            
            # Clean up
            root.destroy()
            
            return directory if directory else None
            
        except ImportError:
            # Fallback to AppleScript if tkinter not available
            return self._pick_directory_applescript()
        except Exception:
            return None
    
    def _pick_directory_applescript(self):
        """Fallback AppleScript method."""
        script = '''
        try
            set chosenFolder to choose folder with prompt "Select folder containing video files:"
            return POSIX path of chosenFolder
        on error
            return ""
        end try
        '''
        
        try:
            result = subprocess.run(['osascript', '-e', script], 
                                  capture_output=True, text=True, timeout=60)
            if result.returncode == 0 and result.stdout.strip():
                return result.stdout.strip()
            return None
        except subprocess.TimeoutExpired:
            return None
        except Exception:
            return None
    
    def _pick_directory_windows(self):
        """Use tkinter for Windows directory picker."""
        try:
            import tkinter as tk
            from tkinter import filedialog
            
            root = tk.Tk()
            root.withdraw()  # Hide the main window
            directory = filedialog.askdirectory(title="Select folder containing video files")
            root.destroy()
            
            return directory if directory else None
        except ImportError:
            return None
    
    def _pick_directory_linux(self):
        """Use tkinter for Linux directory picker."""
        return self._pick_directory_windows()  # Same implementation