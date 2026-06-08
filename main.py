import tkinter as tk
import random
import time
import subprocess
import os

# --- Maze Generation (Recursive Backtracking) ---
def generate_maze(width, height):
    maze = [1] * (width * height)
    
    def carve(x, y):
        maze[y * width + x] = 0
        directions = [(0, -2), (2, 0), (0, 2), (-2, 0)]
        random.shuffle(directions)
        
        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            if 1 <= nx < width - 1 and 1 <= ny < height - 1 and maze[ny * width + nx] == 1:
                maze[(y + dy // 2) * width + (x + dx // 2)] = 0
                carve(nx, ny)

    carve(1, 1)
    maze[1 * width + 1] = 0
    maze[(height - 2) * width + (width - 2)] = 0
    return maze

# --- GUI Application ---
class MazeApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Maze Solver Prototype (BFS vs DFS)")
        
        self.maze_width = 41
        self.maze_height = 41
        self.cell_size = 10
        self.maze_data = []
        
        self.start_pos = (1, 1)
        self.end_pos = (self.maze_width - 2, self.maze_height - 2)
        
        # Setup Frames
        control_frame = tk.Frame(self.root)
        control_frame.pack(side=tk.TOP, pady=10)
        
        btn_generate = tk.Button(control_frame, text="Generate New Maze", command=self.on_generate)
        btn_generate.pack(side=tk.LEFT, padx=10)
        
        btn_solve = tk.Button(control_frame, text="Solve & Compare", command=self.on_solve)
        btn_solve.pack(side=tk.LEFT, padx=10)
        
        canvas_frame = tk.Frame(self.root)
        canvas_frame.pack(side=tk.TOP)
        
        # BFS UI
        bfs_frame = tk.Frame(canvas_frame)
        bfs_frame.pack(side=tk.LEFT, padx=20)
        tk.Label(bfs_frame, text="BFS (Breadth-First Search)", font=("Arial", 14, "bold")).pack()
        self.bfs_canvas = tk.Canvas(bfs_frame, width=self.maze_width * self.cell_size, height=self.maze_height * self.cell_size, bg="white")
        self.bfs_canvas.pack()
        self.bfs_stats = tk.Label(bfs_frame, text="Path Length: - | Nodes Explored: - | Time: - ms")
        self.bfs_stats.pack(pady=5)
        
        # DFS UI
        dfs_frame = tk.Frame(canvas_frame)
        dfs_frame.pack(side=tk.LEFT, padx=20)
        tk.Label(dfs_frame, text="DFS (Depth-First Search)", font=("Arial", 14, "bold")).pack()
        self.dfs_canvas = tk.Canvas(dfs_frame, width=self.maze_width * self.cell_size, height=self.maze_height * self.cell_size, bg="white")
        self.dfs_canvas.pack()
        self.dfs_stats = tk.Label(dfs_frame, text="Path Length: - | Nodes Explored: - | Time: - ms")
        self.dfs_stats.pack(pady=5)
        
        self.on_generate()
        
    def draw_maze(self, canvas):
        canvas.delete("all")
        for y in range(self.maze_height):
            for x in range(self.maze_width):
                idx = y * self.maze_width + x
                if self.maze_data[idx] == 1:
                    color = "black"
                elif (x, y) == self.start_pos:
                    color = "green"
                elif (x, y) == self.end_pos:
                    color = "red"
                else:
                    color = "white"
                
                canvas.create_rectangle(
                    x * self.cell_size, y * self.cell_size,
                    (x + 1) * self.cell_size, (y + 1) * self.cell_size,
                    fill=color, outline="grey" if color == "white" else ""
                )

    def draw_path(self, canvas, path, length):
        for i in range(1, length - 1): # skip start and end
            idx = path[i]
            x = idx % self.maze_width
            y = idx // self.maze_width
            canvas.create_rectangle(
                x * self.cell_size, y * self.cell_size,
                (x + 1) * self.cell_size, (y + 1) * self.cell_size,
                fill="blue", outline=""
            )

    def animate_exploration(self, canvas, explored_nodes, path, path_length, idx=0):
        # Draw 5 nodes per frame to balance speed and visualization
        chunk_size = 5
        end_idx = min(idx + chunk_size, len(explored_nodes))
        
        for i in range(idx, end_idx):
            node_idx = explored_nodes[i]
            x = node_idx % self.maze_width
            y = node_idx // self.maze_width
            
            if (x, y) != self.start_pos and (x, y) != self.end_pos:
                canvas.create_rectangle(
                    x * self.cell_size, y * self.cell_size,
                    (x + 1) * self.cell_size, (y + 1) * self.cell_size,
                    fill="grey", outline=""
                )
                
        if end_idx < len(explored_nodes):
            self.root.after(10, self.animate_exploration, canvas, explored_nodes, path, path_length, end_idx)
        else:
            if path_length > 0:
                self.draw_path(canvas, path, path_length)

    def on_generate(self):
        self.maze_data = generate_maze(self.maze_width, self.maze_height)
        self.draw_maze(self.bfs_canvas)
        self.draw_maze(self.dfs_canvas)
        self.bfs_stats.config(text="Path Length: - | Nodes Explored: - | Time: - ms")
        self.dfs_stats.config(text="Path Length: - | Nodes Explored: - | Time: - ms")
        
    def solve_with(self, mode, canvas, stats_label):
        start_x, start_y = self.start_pos
        end_x, end_y = self.end_pos
        
        input_data = f"{mode} {self.maze_width} {self.maze_height} {start_x} {start_y} {end_x} {end_y}\n"
        input_data += " ".join(map(str, self.maze_data)) + "\n"
        
        exe_path = os.path.join(os.path.dirname(__file__), "solver.exe")
        
        t0 = time.perf_counter()
        
        try:
            process = subprocess.Popen(
                [exe_path], 
                stdin=subprocess.PIPE, 
                stdout=subprocess.PIPE, 
                stderr=subprocess.PIPE,
                text=True
            )
            stdout, stderr = process.communicate(input=input_data)
        except Exception as e:
            stats_label.config(text=f"Error running solver.exe: {e}")
            return

        t1 = time.perf_counter()
        ms_taken = (t1 - t0) *   000
        
        if process.returncode != 0:
            stats_label.config(text=f"Solver failed (code {process.returncode})")
            return
            
        lines = stdout.strip().split("\n")
        if len(lines) < 1:
            return
            
        meta = lines[0].split()
        path_length = int(meta[0])
        nodes_explored = int(meta[1])
        
        explored_nodes = []
        if len(lines) > 1 and nodes_explored > 0:
            explored_nodes = list(map(int, lines[1].split()))
            
        path = []
        if path_length > 0 and len(lines) > 2:
            path = list(map(int, lines[2].split()))
        
        self.draw_maze(canvas)
        stats_label.config(text=f"Path Length: {path_length} | Nodes Explored: {nodes_explored} | Time: {ms_taken:.2f} ms")
        
        # Start animation
        self.animate_exploration(canvas, explored_nodes, path, path_length)

    def on_solve(self):
        # Disable solve button during animation if we wanted, but let's just trigger it
        self.solve_with(0, self.bfs_canvas, self.bfs_stats)
        self.solve_with(1, self.dfs_canvas, self.dfs_stats)

if __name__ == "__main__":
    root = tk.Tk()
    app = MazeApp(root)
    root.mainloop()
