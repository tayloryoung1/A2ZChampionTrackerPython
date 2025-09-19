#!/usr/bin/env python3
"""
Champion Icon Selector GUI

A GUI application that displays League of Legends champion icons in a grid layout.
Users can click icons to select/deselect them, with persistent storage across sessions.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from pathlib import Path
from PIL import Image, ImageTk
import glob

class ChampionFlagsDialog:
    """Dialog for setting champion flags (tier, difficulty, attempts)"""
    
    def __init__(self, parent, champion_name, current_flags=None):
        self.parent = parent
        self.champion_name = champion_name
        self.result = None
        
        # Default values
        self.tier_options = ['', 'S', 'A', 'B', 'C', 'D', 'F']
        self.difficulty_options = ['', 'Baby Mode', 'Easy', 'Medium', 'Challenging', 'Very Complicated']
        
        # Set current values or defaults
        if current_flags:
            self.current_tier = current_flags.get('tier', '')
            self.current_difficulty = current_flags.get('difficulty', '')
            self.current_attempts = current_flags.get('attempts', 0)
        else:
            self.current_tier = ''
            self.current_difficulty = ''
            self.current_attempts = 0
        
        self.create_dialog()
    
    def create_dialog(self):
        """Create the flags dialog window"""
        self.dialog = tk.Toplevel(self.parent)
        self.dialog.title(f"Set Flags for {self.champion_name}")
        self.dialog.geometry("400x300")
        self.dialog.configure(bg="#2b2b2b")
        self.dialog.resizable(False, False)
        
        # Make dialog modal
        self.dialog.transient(self.parent)
        self.dialog.grab_set()
        
        # Center the dialog
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (self.dialog.winfo_width() // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (self.dialog.winfo_height() // 2)
        self.dialog.geometry(f"+{x}+{y}")
        
        # Main frame
        main_frame = tk.Frame(self.dialog, bg="#2b2b2b", padx=20, pady=20)
        main_frame.pack(fill='both', expand=True)
        
        # Title
        title_label = tk.Label(main_frame, text=f"Champion: {self.champion_name}", 
                              bg="#2b2b2b", fg="#ffffff", font=('Arial', 14, 'bold'))
        title_label.pack(pady=(0, 20))
        
        # Tier selection
        tier_frame = tk.Frame(main_frame, bg="#2b2b2b")
        tier_frame.pack(fill='x', pady=5)
        
        tk.Label(tier_frame, text="Tier:", bg="#2b2b2b", fg="#ffffff", 
                font=('Arial', 12)).pack(side='left')
        
        self.tier_var = tk.StringVar(value=self.current_tier)
        tier_combo = ttk.Combobox(tier_frame, textvariable=self.tier_var, 
                                 values=self.tier_options, state='readonly', width=10)
        tier_combo.pack(side='right')
        
        # Difficulty selection
        diff_frame = tk.Frame(main_frame, bg="#2b2b2b")
        diff_frame.pack(fill='x', pady=5)
        
        tk.Label(diff_frame, text="Difficulty:", bg="#2b2b2b", fg="#ffffff", 
                font=('Arial', 12)).pack(side='left')
        
        self.difficulty_var = tk.StringVar(value=self.current_difficulty)
        diff_combo = ttk.Combobox(diff_frame, textvariable=self.difficulty_var, 
                                 values=self.difficulty_options, state='readonly', width=15)
        diff_combo.pack(side='right')
        
        # Attempts selection
        attempts_frame = tk.Frame(main_frame, bg="#2b2b2b")
        attempts_frame.pack(fill='x', pady=5)
        
        tk.Label(attempts_frame, text="Attempts:", bg="#2b2b2b", fg="#ffffff", 
                font=('Arial', 12)).pack(side='left')
        
        self.attempts_var = tk.IntVar(value=self.current_attempts)
        attempts_spin = tk.Spinbox(attempts_frame, from_=0, to=15, textvariable=self.attempts_var, 
                                  width=5, bg="#404040", fg="#ffffff", insertbackground="#ffffff")
        attempts_spin.pack(side='right')
        
        # Buttons frame
        button_frame = tk.Frame(main_frame, bg="#2b2b2b")
        button_frame.pack(fill='x', pady=(30, 0))
        
        # OK and Cancel buttons
        ok_button = tk.Button(button_frame, text="OK", command=self.ok_clicked,
                             bg="#4a9eff", fg="#ffffff", font=('Arial', 10, 'bold'),
                             relief='raised', bd=2, padx=20)
        ok_button.pack(side='right', padx=(5, 0))
        
        cancel_button = tk.Button(button_frame, text="Cancel", command=self.cancel_clicked,
                                 bg="#666666", fg="#ffffff", font=('Arial', 10),
                                 relief='raised', bd=2, padx=20)
        cancel_button.pack(side='right')
        
        # Clear flags button
        clear_button = tk.Button(button_frame, text="Clear Flags", command=self.clear_clicked,
                                bg="#cc4444", fg="#ffffff", font=('Arial', 10),
                                relief='raised', bd=2, padx=20)
        clear_button.pack(side='left')
    
    def ok_clicked(self):
        """Handle OK button click"""
        self.result = {
            'tier': self.tier_var.get(),
            'difficulty': self.difficulty_var.get(),
            'attempts': self.attempts_var.get()
        }
        self.dialog.destroy()
    
    def cancel_clicked(self):
        """Handle Cancel button click"""
        self.result = None
        self.dialog.destroy()
    
    def clear_clicked(self):
        """Handle Clear Flags button click"""
        self.result = 'clear'
        self.dialog.destroy()
    
    def show(self):
        """Show the dialog and return the result"""
        self.dialog.wait_window()
        return self.result

class ChampionSelector:
    def __init__(self, root):
        self.root = root
        self.root.title("League of Legends Champion Selector")
        self.root.geometry("1200x800")
        
        # Set dark theme colors
        self.bg_color = "#2b2b2b"
        self.fg_color = "#ffffff"
        self.selected_color = "#4a9eff"
        self.unselected_color = "#404040"
        self.hover_color = "#555555"
        self.flagged_color = "#ffa500"  # Orange for champions with flags
        
        # Configure root window
        self.root.configure(bg=self.bg_color)
        
        # File paths
        self.icons_dir = Path("champion_icons")
        self.selected_file = Path("selected_champions.json")
        
        # Application state
        self.selected_champions = set()  # Set of champion names that are selected
        self.champion_flags = {}  # Dict of champion_name -> {tier, difficulty, attempts}
        self.champion_buttons = {}
        self.total_champions = 0
        self.current_sort_mode = "alphabetical"  # Default sorting mode
        
        # Drag and drop state
        self.drag_data = {"item": None, "start_x": 0, "start_y": 0}
        self.group_labels = {}  # Store group label widgets for drop zone detection
        
        # Load existing selections
        self.load_selections()
        
        # Setup GUI
        self.setup_ui()
        self.load_champion_icons()
        self.update_progress()
    
    def setup_ui(self):
        """Initialize the user interface components"""
        # Create main frame
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Configure ttk styles for dark theme
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure styles
        style.configure('Dark.TFrame', background=self.bg_color)
        style.configure('Dark.TLabel', background=self.bg_color, foreground=self.fg_color, font=('Arial', 12, 'bold'))
        style.configure('Dark.Horizontal.TProgressbar', background=self.selected_color, troughcolor=self.unselected_color)
        
        main_frame.configure(style='Dark.TFrame')
        
        # Progress frame at the top
        progress_frame = ttk.Frame(main_frame, style='Dark.TFrame')
        progress_frame.pack(fill='x', pady=(0, 10))
        
        # Progress label
        self.progress_label = ttk.Label(progress_frame, text="Selected: 0/0", style='Dark.TLabel')
        self.progress_label.pack(side='left')
        
        # Progress bar
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(progress_frame, variable=self.progress_var, mode='determinate', style='Dark.Horizontal.TProgressbar')
        self.progress_bar.pack(side='right', fill='x', expand=True, padx=(10, 0))
        
        # Sorting buttons frame
        sorting_frame = ttk.Frame(main_frame, style='Dark.TFrame')
        sorting_frame.pack(fill='x', pady=(5, 10))
        
        # Sorting label
        sort_label = ttk.Label(sorting_frame, text="Sort by:", style='Dark.TLabel')
        sort_label.pack(side='left', padx=(0, 10))
        
        # Sorting buttons
        button_style = {
            'font': ('Arial', 10),
            'relief': 'raised',
            'bd': 2,
            'padx': 15,
            'pady': 5
        }
        
        self.sort_buttons = {}
        sort_options = [
            ('alphabetical', 'Alphabetical'),
            ('tier', 'Tier'),
            ('difficulty', 'Difficulty'),
            ('attempts', 'Attempts')
        ]
        
        for sort_key, sort_label_text in sort_options:
            button = tk.Button(
                sorting_frame,
                text=sort_label_text,
                command=lambda key=sort_key: self.change_sort_mode(key),
                **button_style
            )
            button.pack(side='left', padx=(0, 5))
            self.sort_buttons[sort_key] = button
        
        # Update button appearances
        self.update_sort_button_appearances()
        
        # Create scrollable frame for champion grid
        self.create_scrollable_frame(main_frame)
    
    def create_scrollable_frame(self, parent):
        """Create a scrollable frame for the champion grid"""
        # Create canvas and scrollbar
        canvas = tk.Canvas(parent, bg=self.bg_color, highlightthickness=0)
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        
        # Create scrollable frame
        self.scrollable_frame = tk.Frame(canvas, bg=self.bg_color)
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        # Add frame to canvas
        canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Pack canvas and scrollbar
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Bind mousewheel to canvas
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind_all("<MouseWheel>", _on_mousewheel)
        
        self.canvas = canvas
    
    def change_sort_mode(self, sort_mode):
        """Change the current sorting mode and refresh the display"""
        self.current_sort_mode = sort_mode
        self.update_sort_button_appearances()
        self.refresh_champion_grid()
    
    def update_sort_button_appearances(self):
        """Update the visual appearance of sorting buttons based on current mode"""
        for sort_key, button in self.sort_buttons.items():
            if sort_key == self.current_sort_mode:
                # Active button
                button.config(
                    bg=self.selected_color,
                    fg='white',
                    activebackground=self.selected_color,
                    activeforeground='white'
                )
            else:
                # Inactive button
                button.config(
                    bg=self.unselected_color,
                    fg=self.fg_color,
                    activebackground=self.hover_color,
                    activeforeground=self.fg_color
                )
    
    def refresh_champion_grid(self):
        """Clear and reload the champion grid with current sorting"""
        # Clear existing buttons and group labels
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        self.champion_buttons.clear()
        self.group_labels.clear()
        
        # Reload with current sorting
        self.load_champion_icons()
    
    def get_sorted_champions(self, icon_files):
        """Sort champions based on current sort mode and return grouped data"""
        champions_data = []
        for icon_file in icon_files:
            champion_name = icon_file.stem
            champions_data.append((champion_name, icon_file))
        
        if self.current_sort_mode == "alphabetical":
            return self.sort_alphabetically(champions_data)
        elif self.current_sort_mode == "tier":
            return self.sort_by_tier(champions_data)
        elif self.current_sort_mode == "difficulty":
            return self.sort_by_difficulty(champions_data)
        elif self.current_sort_mode == "attempts":
            return self.sort_by_attempts(champions_data)
        else:
            return self.sort_alphabetically(champions_data)  # Default fallback
    
    def sort_alphabetically(self, champions_data):
        """Sort champions alphabetically and group by first letter"""
        champions_data.sort(key=lambda x: x[0])  # Sort by champion name
        
        grouped = {}
        for champion_name, icon_file in champions_data:
            first_letter = champion_name[0].upper()
            if first_letter not in grouped:
                grouped[first_letter] = []
            grouped[first_letter].append((champion_name, icon_file))
        
        return grouped
    
    def sort_by_tier(self, champions_data):
        """Sort champions by tier and group by tier level"""
        tier_order = ['S', 'A', 'B', 'C', 'D', 'F', '']  # Empty string for unranked
        
        def get_tier(champion_name):
            flags = self.champion_flags.get(champion_name, {})
            tier = flags.get('tier', '')
            return tier_order.index(tier) if tier in tier_order else len(tier_order)
        
        champions_data.sort(key=lambda x: (get_tier(x[0]), x[0]))  # Sort by tier, then name
        
        grouped = {}
        for champion_name, icon_file in champions_data:
            flags = self.champion_flags.get(champion_name, {})
            tier = flags.get('tier', '')
            tier_label = f"Tier {tier}" if tier else "Unranked"
            
            if tier_label not in grouped:
                grouped[tier_label] = []
            grouped[tier_label].append((champion_name, icon_file))
        
        return grouped
    
    def sort_by_difficulty(self, champions_data):
        """Sort champions by difficulty and group by difficulty level"""
        difficulty_order = ['Baby Mode', 'Easy', 'Medium', 'Challenging', 'Very Complicated', '']
        
        def get_difficulty(champion_name):
            flags = self.champion_flags.get(champion_name, {})
            difficulty = flags.get('difficulty', '')
            return difficulty_order.index(difficulty) if difficulty in difficulty_order else len(difficulty_order)
        
        champions_data.sort(key=lambda x: (get_difficulty(x[0]), x[0]))  # Sort by difficulty, then name
        
        grouped = {}
        for champion_name, icon_file in champions_data:
            flags = self.champion_flags.get(champion_name, {})
            difficulty = flags.get('difficulty', '')
            difficulty_label = difficulty if difficulty else "No Difficulty Set"
            
            if difficulty_label not in grouped:
                grouped[difficulty_label] = []
            grouped[difficulty_label].append((champion_name, icon_file))
        
        return grouped
    
    def sort_by_attempts(self, champions_data):
        """Sort champions by attempts and group by attempt count"""
        def get_attempts(champion_name):
            flags = self.champion_flags.get(champion_name, {})
            return flags.get('attempts', 0)
        
        champions_data.sort(key=lambda x: (-get_attempts(x[0]), x[0]))  # Sort by attempts (descending), then name
        
        grouped = {}
        for champion_name, icon_file in champions_data:
            flags = self.champion_flags.get(champion_name, {})
            attempts = flags.get('attempts', 0)
            attempts_label = f"{attempts} Attempts" if attempts > 0 else "0 Attempts"
            
            if attempts_label not in grouped:
                grouped[attempts_label] = []
            grouped[attempts_label].append((champion_name, icon_file))
        
        return grouped
    
    def create_group_label(self, text, row, max_cols):
        """Create a section header label for grouping"""
        label_frame = tk.Frame(self.scrollable_frame, bg=self.bg_color, height=40)
        label_frame.grid(row=row, column=0, columnspan=max_cols, sticky='ew', pady=(10, 5))
        label_frame.grid_propagate(False)
        
        label = tk.Label(
            label_frame,
            text=text,
            bg=self.bg_color,
            fg=self.selected_color,
            font=('Arial', 14, 'bold'),
            anchor='w'
        )
        label.pack(side='left', padx=10, fill='y')
        
        # Add a subtle separator line
        separator = tk.Frame(label_frame, bg=self.hover_color, height=2)
        separator.pack(side='bottom', fill='x', padx=10)
        
        # Store group label for drop zone detection
        self.group_labels[text] = label_frame
        
        # Add drop zone functionality if in sortable mode
        if self.current_sort_mode in ['difficulty', 'tier', 'attempts']:
            self.setup_drop_zone(label_frame, text)
    
    def load_selections(self):
        """Load previously selected champions from JSON file"""
        try:
            if self.selected_file.exists():
                with open(self.selected_file, 'r') as f:
                    data = json.load(f)
                    
                    # Handle backward compatibility
                    if isinstance(data, list):
                        # Old format: just a list of champion names
                        self.selected_champions = set(data)
                        self.champion_flags = {}
                    elif isinstance(data, dict):
                        # New format: dict with selected and flags
                        self.selected_champions = set(data.get('selected', []))
                        self.champion_flags = data.get('flags', {})
                    else:
                        # Invalid format, start fresh
                        self.selected_champions = set()
                        self.champion_flags = {}
            else:
                self.selected_champions = set()
                self.champion_flags = {}
        except (json.JSONDecodeError, FileNotFoundError) as e:
            print(f"Error loading selections: {e}")
            self.selected_champions = set()
            self.champion_flags = {}
    
    def save_selections(self):
        """Save current selections to JSON file"""
        try:
            data = {
                'selected': list(self.selected_champions),
                'flags': self.champion_flags
            }
            with open(self.selected_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save selections: {e}")
    
    def load_champion_icons(self):
        """Load and display champion icons in a grid layout with current sorting"""
        if not self.icons_dir.exists():
            messagebox.showerror("Error", f"Champions icons directory not found: {self.icons_dir}")
            return
        
        # Get all PNG files in the icons directory
        icon_files = list(self.icons_dir.glob("*.png"))
        
        self.total_champions = len(icon_files)
        
        if self.total_champions == 0:
            messagebox.showwarning("Warning", "No champion icons found!")
            return
        
        # Set maximum icons per row
        max_cols = 12
        
        # Get grouped and sorted champions based on current sort mode
        grouped_champions = self.get_sorted_champions(icon_files)
        
        # Create champion buttons in grid with labels and spacing between groups
        current_row = 0
        
        # Handle different group orderings based on sort mode
        if self.current_sort_mode == "tier":
            # Custom order for tiers
            tier_order = ['Tier S', 'Tier A', 'Tier B', 'Tier C', 'Tier D', 'Tier F', 'Unranked']
            group_keys = [key for key in tier_order if key in grouped_champions]
        elif self.current_sort_mode == "difficulty":
            # Custom order for difficulties
            diff_order = ['Baby Mode', 'Easy', 'Medium', 'Challenging', 'Very Complicated', 'No Difficulty Set']
            group_keys = [key for key in diff_order if key in grouped_champions]
        elif self.current_sort_mode == "attempts":
            # Sort by attempt count (numerical, descending)
            group_keys = sorted(grouped_champions.keys(), key=lambda x: -int(x.split()[0]) if x.split()[0].isdigit() else -999)
        else:
            # Alphabetical sorting (default)
            group_keys = sorted(grouped_champions.keys())
        
        for group_key in group_keys:
            champions = grouped_champions[group_key]
            
            # Add group label if we have champions
            if champions:
                self.create_group_label(group_key, current_row, max_cols)
                current_row += 1
            
            # Place champions for this group
            for i, (champion_name, icon_file) in enumerate(champions):
                row = current_row + (i // max_cols)
                col = i % max_cols
                self.create_champion_button(champion_name, icon_file, row, col)
            
            # Update current_row for next group (add spacing)
            import math
            rows_used = math.ceil(len(champions) / max_cols)
            current_row += rows_used
            
            # Add extra spacing between groups (except after last group)
            if group_key != group_keys[-1]:
                current_row += 1
    
    def create_champion_button(self, champion_name, icon_path, row, col):
        """Create a clickable champion icon button"""
        try:
            # Load and resize image
            image = Image.open(icon_path)
            image = image.resize((64, 64), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(image)
            
            # Create button frame with fixed size
            button_frame = tk.Frame(self.scrollable_frame, bg=self.bg_color, width=84, height=84)
            button_frame.grid(row=row, column=col, padx=2, pady=2)
            button_frame.grid_propagate(False)  # Prevent frame from shrinking
            
            # Create button with fixed dimensions
            button = tk.Button(
                button_frame,
                image=photo,
                compound='top',
                text=champion_name,
                font=('Arial', 8),
                width=80,
                height=80,
                bd=2,
                relief='raised',
                command=lambda name=champion_name: self.toggle_champion(name)
            )
            button.image = photo  # Keep a reference to prevent garbage collection
            button.pack(fill='both', expand=True)
            
            # Bind right-click event to show flags dialog
            button.bind("<Button-3>", lambda event, name=champion_name: self.show_champion_flags(name))
            
            # Add drag and drop functionality for sortable modes
            if self.current_sort_mode in ['difficulty', 'tier', 'attempts']:
                self.setup_drag_events(button, champion_name)
                # Also setup the button frame as a drop zone
                self.setup_button_drop_zone(button_frame, champion_name)
            
            # Store button reference
            self.champion_buttons[champion_name] = button
            
            # Update button appearance based on selection state
            self.update_button_appearance(champion_name)
            
        except Exception as e:
            print(f"Error loading icon for {champion_name}: {e}")
    
    def show_champion_flags(self, champion_name):
        """Show the champion flags dialog"""
        current_flags = self.champion_flags.get(champion_name, None)
        dialog = ChampionFlagsDialog(self.root, champion_name, current_flags)
        result = dialog.show()
        
        if result is not None:
            if result == 'clear':
                # Remove flags for this champion
                if champion_name in self.champion_flags:
                    del self.champion_flags[champion_name]
            else:
                # Set new flags
                self.champion_flags[champion_name] = result
            
            # Update button appearance and save
            self.update_button_appearance(champion_name)
            self.save_selections()
    
    def toggle_champion(self, champion_name):
        """Toggle selection state of a champion"""
        if champion_name in self.selected_champions:
            self.selected_champions.remove(champion_name)
        else:
            self.selected_champions.add(champion_name)
        
        # Update button appearance
        self.update_button_appearance(champion_name)
        
        # Update progress display
        self.update_progress()
        
        # Save selections
        self.save_selections()
    
    def setup_drag_events(self, button, champion_name):
        """Setup drag and drop events for a champion button"""
        button.bind("<ButtonPress-1>", lambda event: self.on_drag_start(event, champion_name))
        button.bind("<B1-Motion>", lambda event: self.on_drag_motion(event, champion_name))
        button.bind("<ButtonRelease-1>", lambda event: self.on_drag_release(event, champion_name))
    
    def setup_drop_zone(self, label_frame, group_name):
        """Setup drop zone events for a group label"""
        label_frame.bind("<Enter>", lambda event: self.on_drop_zone_enter(event, group_name))
        label_frame.bind("<Leave>", lambda event: self.on_drop_zone_leave(event, group_name))
        
        # Also bind to the child label widget
        for child in label_frame.winfo_children():
            if isinstance(child, tk.Label):
                child.bind("<Enter>", lambda event: self.on_drop_zone_enter(event, group_name))
                child.bind("<Leave>", lambda event: self.on_drop_zone_leave(event, group_name))
    
    def setup_button_drop_zone(self, button_frame, champion_name):
        """Setup drop zone events for champion button areas"""
        # Get the group this champion belongs to
        group_name = self.get_current_group(champion_name)
        if group_name:
            button_frame.bind("<Enter>", lambda event: self.on_drop_zone_enter(event, group_name))
            button_frame.bind("<Leave>", lambda event: self.on_drop_zone_leave(event, group_name))
            
            # Also bind to the button itself
            for child in button_frame.winfo_children():
                if isinstance(child, tk.Button):
                    child.bind("<Enter>", lambda event: self.on_button_drop_zone_enter(event, group_name, champion_name))
                    child.bind("<Leave>", lambda event: self.on_button_drop_zone_leave(event, group_name, champion_name))
    
    def on_drag_start(self, event, champion_name):
        """Handle start of drag operation"""
        self.drag_data["item"] = champion_name
        self.drag_data["start_x"] = event.x_root
        self.drag_data["start_y"] = event.y_root
        
        # Change cursor to indicate drag
        self.root.config(cursor="hand2")
        
        # Highlight the dragged item
        if champion_name in self.champion_buttons:
            button = self.champion_buttons[champion_name]
            button.config(relief='sunken', bd=4)
    
    def on_drag_motion(self, event, champion_name):
        """Handle drag motion"""
        if self.drag_data["item"] == champion_name:
            # Calculate distance moved
            dx = abs(event.x_root - self.drag_data["start_x"])
            dy = abs(event.y_root - self.drag_data["start_y"])
            
            # Only start visual drag if moved far enough
            if dx > 5 or dy > 5:
                self.root.config(cursor="crosshair")
    
    def on_drag_release(self, event, champion_name):
        """Handle end of drag operation"""
        if self.drag_data["item"] == champion_name:
            # Reset cursor
            self.root.config(cursor="")
            
            # Reset button appearance
            if champion_name in self.champion_buttons:
                button = self.champion_buttons[champion_name]
                button.config(relief='raised', bd=2)
            
            # Check if dropped on a valid drop zone
            drop_target = self.get_drop_target(event.x_root, event.y_root)
            if drop_target and drop_target != self.get_current_group(champion_name):
                self.move_champion_to_group(champion_name, drop_target)
            
            # Clear drag data
            self.drag_data["item"] = None
    
    def on_drop_zone_enter(self, event, group_name):
        """Handle mouse entering a drop zone during drag"""
        if self.drag_data["item"] is not None:
            # Highlight the drop zone
            if group_name in self.group_labels:
                label_frame = self.group_labels[group_name]
                label_frame.config(bg="#4a9eff")
                for child in label_frame.winfo_children():
                    if isinstance(child, tk.Label):
                        child.config(bg="#4a9eff")
    
    def on_drop_zone_leave(self, event, group_name):
        """Handle mouse leaving a drop zone during drag"""
        if self.drag_data["item"] is not None:
            # Remove drop zone highlight
            if group_name in self.group_labels:
                label_frame = self.group_labels[group_name]
                label_frame.config(bg=self.bg_color)
                for child in label_frame.winfo_children():
                    if isinstance(child, tk.Label):
                        child.config(bg=self.bg_color)
    
    def on_button_drop_zone_enter(self, event, group_name, champion_name):
        """Handle mouse entering a button drop zone during drag"""
        # Only highlight if dragging a different champion
        if self.drag_data["item"] is not None and self.drag_data["item"] != champion_name:
            self.on_drop_zone_enter(event, group_name)
    
    def on_button_drop_zone_leave(self, event, group_name, champion_name):
        """Handle mouse leaving a button drop zone during drag"""
        if self.drag_data["item"] is not None and self.drag_data["item"] != champion_name:
            self.on_drop_zone_leave(event, group_name)
    
    def get_drop_target(self, x, y):
        """Find which group the mouse is over (including button areas)"""
        try:
            # Get the widget at the current mouse position
            widget = self.root.winfo_containing(x, y)
            if not widget:
                return None
            
            # First check if we're over a group label
            for group_name, label_frame in self.group_labels.items():
                current = widget
                while current:
                    if current == label_frame:
                        return group_name
                    # Check if current widget is a child of label_frame
                    if hasattr(current, 'master') and current.master == label_frame:
                        return group_name
                    current = getattr(current, 'master', None)
            
            # If not over a group label, check if we're over a champion button
            # and return the group that champion belongs to
            current = widget
            while current:
                # Check if this is a champion button
                for champion_name, button in self.champion_buttons.items():
                    if current == button or (hasattr(current, 'master') and current.master == button.master):
                        # Don't allow dropping on the same champion being dragged
                        if champion_name != self.drag_data["item"]:
                            return self.get_current_group(champion_name)
                        return None
                current = getattr(current, 'master', None)
                
        except tk.TclError:
            pass
        return None
    
    def get_current_group(self, champion_name):
        """Get the current group of a champion based on sort mode"""
        if self.current_sort_mode == "tier":
            flags = self.champion_flags.get(champion_name, {})
            tier = flags.get('tier', '')
            return f"Tier {tier}" if tier else "Unranked"
        elif self.current_sort_mode == "difficulty":
            flags = self.champion_flags.get(champion_name, {})
            difficulty = flags.get('difficulty', '')
            return difficulty if difficulty else "No Difficulty Set"
        elif self.current_sort_mode == "attempts":
            flags = self.champion_flags.get(champion_name, {})
            attempts = flags.get('attempts', 0)
            return f"{attempts} Attempts" if attempts > 0 else "0 Attempts"
        return None
    
    def move_champion_to_group(self, champion_name, target_group):
        """Move a champion to a different group by updating their flags"""
        if champion_name not in self.champion_flags:
            self.champion_flags[champion_name] = {}
        
        if self.current_sort_mode == "tier":
            # Extract tier from group name (e.g., "Tier S" -> "S")
            if target_group.startswith("Tier "):
                new_tier = target_group.replace("Tier ", "")
                self.champion_flags[champion_name]['tier'] = new_tier
            elif target_group == "Unranked":
                self.champion_flags[champion_name]['tier'] = ''
        
        elif self.current_sort_mode == "difficulty":
            if target_group == "No Difficulty Set":
                self.champion_flags[champion_name]['difficulty'] = ''
            else:
                self.champion_flags[champion_name]['difficulty'] = target_group
        
        elif self.current_sort_mode == "attempts":
            # Extract attempts number from group name (e.g., "5 Attempts" -> 5)
            try:
                new_attempts = int(target_group.split()[0])
                self.champion_flags[champion_name]['attempts'] = new_attempts
            except (ValueError, IndexError):
                self.champion_flags[champion_name]['attempts'] = 0
        
        # Save changes and refresh the grid
        self.save_selections()
        self.refresh_champion_grid()
    
    def update_button_appearance(self, champion_name):
        """Update the visual appearance of a champion button based on selection state"""
        if champion_name in self.champion_buttons:
            button = self.champion_buttons[champion_name]
            has_flags = champion_name in self.champion_flags
            
            if champion_name in self.selected_champions:
                button.config(
                    bg=self.selected_color, 
                    activebackground=self.selected_color,
                    fg='white',
                    activeforeground='white',
                    relief='raised', 
                    bd=3 if has_flags else 2
                )
            else:
                # Show different color if champion has flags
                bg_color = self.flagged_color if has_flags else self.unselected_color
                button.config(
                    bg=bg_color, 
                    activebackground=self.hover_color,
                    fg=self.fg_color,
                    activeforeground=self.fg_color,
                    relief='raised', 
                    bd=3 if has_flags else 2
                )
    
    def update_progress(self):
        """Update the progress bar and label"""
        selected_count = len(self.selected_champions)
        
        # Update label
        self.progress_label.config(text=f"Progress: {selected_count}/{self.total_champions}")
        
        # Update progress bar
        if self.total_champions > 0:
            progress_percentage = (selected_count / self.total_champions) * 100
            self.progress_var.set(progress_percentage)

def main():
    """Main function to run the application"""
    root = tk.Tk()
    app = ChampionSelector(root)
    
    # Center the window on screen
    root.update_idletasks()
    x = (root.winfo_screenwidth() // 2) - (root.winfo_width() // 2)
    y = (root.winfo_screenheight() // 2) - (root.winfo_height() // 2)
    root.geometry(f"+{x}+{y}")
    
    root.mainloop()

if __name__ == "__main__":
    main()