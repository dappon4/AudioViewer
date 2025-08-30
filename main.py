import viewer
import tkinter as tk
from tkinter import filedialog, ttk
from PIL import Image, ImageTk
import os
import argparse

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Tkinter File Viewer")
    parser.add_argument("--dir", "-d", dest="directory", help="Directory to open on startup", default=None)
    args = parser.parse_args()

    app = viewer.FileViewerApp()
    if args.directory:
        start_dir = os.path.abspath(os.path.expanduser(args.directory))
        if os.path.isdir(start_dir):
            app.current_folder = start_dir
            # Show thumbnails immediately so the provided directory is displayed on launch
            app.show_thumbnails()
        else:
            print(f"Warning: provided --dir '{args.directory}' is not a directory. Starting normally.")
    app.mainloop()