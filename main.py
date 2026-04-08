import tkinter as tk
from home_ui import HomeUI

def main():
    root = tk.Tk()
    app = HomeUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
