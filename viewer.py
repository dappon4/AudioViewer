import os
import tkinter as tk
from tkinter import filedialog, ttk
import os
import pickle
from PIL import ImageTk
from styles import FONTS, COLORS, THUMBNAIL_SIZE, DETAILED_THUMB_SIZE, GRID_COLS, MAX_FOLDER_LABEL_CHARS
import utils


class FileViewerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("File Viewer")
        self.geometry("1200x800")
        self.configure(bg=COLORS["bg"])
        self.current_folder = None
        self.photo_cache = {}
        self.selected_folder = None  # Track selected thumbnail
        self.thumbnail_cards = {}    # folder_path -> card frame
        
        # load cache if available
        self.thumbnail_cache = {}
        if os.path.exists("thumbnail_cache.pkl"):
            with open("thumbnail_cache.pkl", "rb") as f:
                self.thumbnail_cache = pickle.load(f)
        
        self.protocol("WM_DELETE_WINDOW", self.on_close) # save cache on close
        
        # ttk style
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TButton", font=FONTS["button"], foreground=COLORS["accent"], background=COLORS["bg"])
        style.configure("TLabel", font=FONTS["normal"], foreground=COLORS["text"], background=COLORS["bg"])
        style.configure("Info.TLabel", font=FONTS["small"], foreground=COLORS["text"], background=COLORS["bg"])
        style.configure("Treeview", background=COLORS["bg"], foreground=COLORS["text"], fieldbackground=COLORS["bg"])
        style.map("Treeview", background=[("selected", COLORS["accent"])])
        # Modern dark scrollbar style
        style.element_create("Custom.Vertical.Scrollbar.trough", "from", "clam")
        style.layout("Custom.Vertical.TScrollbar",
            [('Custom.Vertical.Scrollbar.trough', {'children': [
                ('Vertical.Scrollbar.thumb', {'expand': '1', 'sticky': 'nswe'})
            ], 'sticky': 'nswe'})]
        )
        style.configure("Custom.Vertical.TScrollbar", background=COLORS["bg"], troughcolor=COLORS["bg"], bordercolor=COLORS["bg"], arrowcolor=COLORS["accent"])

        # main container
        self.main_frame = tk.Frame(self, bg=COLORS["bg"])
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        self.create_folder_selection_screen()

    
    def on_close(self):
        """Handles application exit."""
        self.save_cache()
        self.destroy()

    def create_folder_selection_screen(self):
        """Creates the initial screen with a button to select a folder."""
        # Clear any existing widgets
        for widget in self.main_frame.winfo_children():
            widget.destroy()

        select_button = ttk.Button(self.main_frame, text="Select Folder", command=self.select_folder)
        select_button.pack(expand=True, padx=20, pady=20)

    def select_folder(self):
        """Opens a dialog for the user to select a directory."""
        folder_path = filedialog.askdirectory()
        if folder_path:
            self.current_folder = folder_path
            self.show_thumbnails()

    def show_thumbnails(self):
        """Displays the thumbnail grid (no information panel)."""
        # Clear existing widgets
        for widget in self.main_frame.winfo_children():
            widget.destroy()

        self.thumbnail_cards = {}

        self.main_view_frame = tk.Frame(self.main_frame, bg=COLORS["bg"])
        self.main_view_frame.pack(fill=tk.BOTH, expand=True)

        # Only thumbnails, no info panel
        self.thumbnail_frame = tk.Frame(self.main_view_frame, bg=COLORS["bg"])
        self.thumbnail_frame.pack(fill=tk.BOTH, expand=True, padx=12, pady=12)

        # scrollable thumbnails canvas
        canvas = tk.Canvas(self.thumbnail_frame, bg=COLORS["bg"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.thumbnail_frame, orient="vertical", command=canvas.yview, style="Custom.Vertical.TScrollbar")
        # Set scrollable_frame background to dark
        scrollable_frame = ttk.Frame(canvas, style="TFrame")
        scrollable_frame.configure(style="TFrame")

        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # subfolders
        subfolders = [d for d in os.listdir(self.current_folder) if os.path.isdir(os.path.join(self.current_folder, d))]
        row, col = 0, 0
        for folder in subfolders:
            folder_path = os.path.join(self.current_folder, folder)
            is_selected = (self.selected_folder == folder_path)
            card_bg = COLORS["selected"] if is_selected else COLORS["bg"]

            # Fully dark card background
            card = tk.Frame(scrollable_frame, bg=card_bg, relief=tk.FLAT, borderwidth=0, padx=8, pady=8)
            card.grid(row=row, column=col, padx=8, pady=8, sticky="n")
            self.thumbnail_cards[folder_path] = card

            img = utils.load_thumbnail_image(folder_path, THUMBNAIL_SIZE, self.thumbnail_cache)
            photo = ImageTk.PhotoImage(img)
            self.photo_cache[folder] = photo
            thumb_label = tk.Label(card, image=photo, bd=0, bg=card_bg)
            thumb_label.pack()

            truncated_name = utils.truncate_folder_name(folder, MAX_FOLDER_LABEL_CHARS)
            folder_label = tk.Label(card, text=truncated_name, font=FONTS["small"], bg=card_bg, fg=COLORS["text"])
            folder_label.pack(pady=(6, 0))

            thumb_label.bind("<Button-1>", lambda e, f=folder_path: self.on_thumbnail_click(f))
            thumb_label.bind("<Double-Button-1>", lambda e, f=folder_path: self.show_detailed_view(f))

            col += 1
            if col == GRID_COLS:
                col = 0
                row += 1

    def on_thumbnail_click(self, folder_path):
        # Only update highlight, do not redraw all widgets
        prev_selected = self.selected_folder
        self.selected_folder = folder_path
        if prev_selected and prev_selected in self.thumbnail_cards:
            self.thumbnail_cards[prev_selected].configure(bg=COLORS["bg"])
            for child in self.thumbnail_cards[prev_selected].winfo_children():
                child.configure(bg=COLORS["bg"])
        if folder_path in self.thumbnail_cards:
            self.thumbnail_cards[folder_path].configure(bg=COLORS["selected"])
            for child in self.thumbnail_cards[folder_path].winfo_children():
                child.configure(bg=COLORS["selected"])

    def show_detailed_view(self, folder_path):
        """Switches to the detailed view of a specific folder."""
        # Clear existing widgets
        for widget in self.main_frame.winfo_children():
            widget.destroy()

        self.detailed_view_frame = tk.Frame(self.main_frame, bg=COLORS["bg"])
        self.detailed_view_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        top_frame = tk.Frame(self.detailed_view_frame, bg=COLORS["bg"])
        top_frame.pack(fill=tk.X)

        img = utils.load_thumbnail_image(folder_path, DETAILED_THUMB_SIZE, self.thumbnail_cache)
        photo = ImageTk.PhotoImage(img)
        self.detailed_photo = photo
        thumb_label = tk.Label(top_frame, image=photo, bd=0, bg=COLORS["bg"])
        thumb_label.pack(side=tk.LEFT, padx=(0, 20))

        info_frame = tk.Frame(top_frame, bg=COLORS["bg"])
        info_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)

        folder_name = os.path.basename(folder_path)
        folder_label = tk.Label(info_frame, text=folder_name, font=FONTS["title"], bg=COLORS["bg"], fg=COLORS["text"])
        folder_label.pack(anchor="nw")

        num_items = len(os.listdir(folder_path))
        size_bytes = utils.folder_size(folder_path)
        meta_label = tk.Label(info_frame, text=f"Items: {num_items} | Size: {utils.human_readable_size(size_bytes)}", font=FONTS["subtitle"], bg=COLORS["bg"], fg=COLORS["text"])
        meta_label.pack(anchor="nw")

        ttk.Separator(self.detailed_view_frame, orient="horizontal").pack(fill=tk.X, pady=10)

        file_list_frame = tk.Frame(self.detailed_view_frame, bg=COLORS["bg"])
        file_list_frame.pack(fill=tk.BOTH, expand=True)

        tree = ttk.Treeview(file_list_frame, columns=("Type", "Size"), show="tree")
        tree.heading("#0", text="File Structure", anchor="w")
        tree.heading("Type", text="Type")
        tree.heading("Size", text="Size")
        tree.column("#0", minwidth=0, width=600, stretch=True)
        tree.column("Type", width=100)
        tree.column("Size", width=120)

        tree_scrollbar = ttk.Scrollbar(file_list_frame, orient="vertical", command=tree.yview)
        tree.configure(yscroll=tree_scrollbar.set)
        tree_scrollbar.pack(side="right", fill="y")
        tree.pack(side="left", fill="both", expand=True)

        self.populate_tree(tree, folder_path, "")

        back_button = ttk.Button(self.detailed_view_frame, text="< Back", command=self.show_thumbnails)
        back_button.pack(side=tk.BOTTOM, pady=10)

    def populate_tree(self, tree, path, parent_node):
        """Recursively populates the Treeview with files and subfolders."""
        try:
            items = sorted(os.listdir(path))
        except Exception:
            items = []
        for item in items:
            item_path = os.path.join(path, item)
            item_type = "Folder" if os.path.isdir(item_path) else "File"
            try:
                size_bytes = os.path.getsize(item_path)
                size_str = utils.human_readable_size(size_bytes)
            except Exception:
                size_str = "N/A"
            node_id = tree.insert(parent_node, "end", text=item, values=(item_type, size_str))
            if os.path.isdir(item_path):
                self.populate_tree(tree, item_path, node_id)
    
    def remove_cache(self):
        self.thumbnail_cache.clear()
        if os.path.exists("thumbnail_cache.pkl"):
            os.remove("thumbnail_cache.pkl")

    def save_cache(self):
        with open("thumbnail_cache.pkl", "wb") as f:
            pickle.dump(self.thumbnail_cache, f)
