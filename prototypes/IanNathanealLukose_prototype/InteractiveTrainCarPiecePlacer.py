import tkinter as tk
from tkinter import messagebox

class Route:
    def __init__(self, route_id, city1, city2, length):
        self.route_id = route_id
        self.city1 = city1
        self.city2 = city2
        self.length = length
        self.claimed_by = None
        self.claimed_color = None

class TrainPiecePlacer:
    def __init__(self, root):
        self.root = root
        self.root.title("Train Piece Placer - Ticket to Ride")
        self.root.geometry("500x400")
        
        self.routes = [
            Route("R1", "Paris", "Berlin", 3),
            Route("R2", "Berlin", "Warsaw", 4),
            Route("R3", "Warsaw", "Moscow", 5),
            Route("R4", "Paris", "Lyon", 2),
            Route("R5", "Lyon", "Milan", 3)
        ]
        
        self.selected_color = None
        self.create_widgets()
    
    def create_widgets(self):
        # Title
        title = tk.Label(self.root, text="Claim a Route!", font=("Arial", 16, "bold"))
        title.pack(pady=10)
        
        # Color selection
        color_frame = tk.Frame(self.root, bg="lightgray")
        color_frame.pack(pady=10, padx=10, fill=tk.X)
        
        tk.Label(color_frame, text="Select Train Color:", font=("Arial", 12), bg="lightgray").pack(anchor=tk.W)
        
        button_frame = tk.Frame(color_frame, bg="lightgray")
        button_frame.pack(fill=tk.X, pady=5)
        
        colors = ["Red", "Blue", "Green", "Yellow"]
        for color in colors:
            btn = tk.Button(
                button_frame,
                text=color,
                bg=color.lower(),
                fg="white",
                width=10,
                command=lambda c=color: self.select_color(c)
            )
            btn.pack(side=tk.LEFT, padx=5)
        
        # Selected color display
        self.color_label = tk.Label(self.root, text="No color selected", font=("Arial", 10))
        self.color_label.pack(pady=5)
        
        # Routes
        tk.Label(self.root, text="Available Routes:", font=("Arial", 12, "bold")).pack(pady=10)
        
        routes_frame = tk.Frame(self.root)
        routes_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        for route in self.routes:
            self.display_route(routes_frame, route)
    
    def select_color(self, color):
        self.selected_color = color
        self.color_label.config(text=f"Selected: {color}")
    
    def display_route(self, parent, route):
        if route.claimed_by:
            status = f"✓ Claimed by {route.claimed_by} ({route.claimed_color})"
            bg = "lightgray"
        else:
            status = "Available"
            bg = "lightblue"
        
        route_btn = tk.Button(
            parent,
            text=f"{route.city1} - {route.city2} (Length: {route.length}) | {status}",
            bg=bg,
            justify=tk.LEFT,
            command=lambda r=route: self.claim_route(r),
            state=tk.NORMAL if not route.claimed_by else tk.DISABLED
        )
        route_btn.pack(fill=tk.X, pady=5)
    
    def claim_route(self, route):
        if not self.selected_color:
            messagebox.showwarning("No Color", "Please select a train color first!")
            return
        
        if route.claimed_by:
            messagebox.showinfo("Already Claimed", f"This route is already claimed by {route.claimed_by}!")
            return
        
        route.claimed_by = "Player 1"
        route.claimed_color = self.selected_color
        messagebox.showinfo("Success", f"Route claimed with {self.selected_color} trains!")
        
        # Refresh display
        self.root.destroy()
        root = tk.Tk()
        app = TrainPiecePlacer(root)
        root.mainloop()

if __name__ == "__main__":
    root = tk.Tk()
    app = TrainPiecePlacer(root)
    root.mainloop()