import sys
import os

# Add package directory to sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from Views.main_window import LinuxMainWindow

def main():
    app = LinuxMainWindow()
    app.mainloop()

if __name__ == "__main__":
    main()
