#include <stdio.h>
#include <stdlib.h>
#include <stdbool.h>

// Directions: Up, Right, Down, Left
int dx[] = {0, 1, 0, -1};
int dy[] = {-1, 0, 1, 0};

void reconstruct_path(int* parent, int start_idx, int end_idx, int* path_output, int* path_length) {
    int curr = end_idx;
    int count = 0;
    while (curr != -1) {
        count++;
        if (curr == start_idx) break;
        curr = parent[curr];
    }
    *path_length = count;
    curr = end_idx;
    for (int i = count - 1; i >= 0; i--) {
        path_output[i] = curr;
        curr = parent[curr];
    }
}

void solve_maze_bfs(int* maze, int width, int height, int start_x, int start_y, int end_x, int end_y, int* path_output, int* path_length, int* explored_output, int* nodes_explored) {
    int total_cells = width * height;
    int start_idx = start_y * width + start_x;
    int end_idx = end_y * width + end_x;
    
    bool* visited = (bool*)calloc(total_cells, sizeof(bool));
    int* parent = (int*)malloc(total_cells * sizeof(int));
    for (int i = 0; i < total_cells; i++) parent[i] = -1;
    
    int* queue = (int*)malloc(total_cells * sizeof(int));
    int head = 0, tail = 0;
    
    queue[tail++] = start_idx;
    visited[start_idx] = true;
    
    *nodes_explored = 0;
    *path_length = 0;
    bool found = false;
    
    while (head < tail) {
        int curr = queue[head++];
        explored_output[(*nodes_explored)++] = curr;
        
        if (curr == end_idx) {
            found = true;
            break;
        }
        
        int cx = curr % width;
        int cy = curr / width;
        
        for (int i = 0; i < 4; i++) {
            int nx = cx + dx[i];
            int ny = cy + dy[i];
            int nidx = ny * width + nx;
            if (nx >= 0 && nx < width && ny >= 0 && ny < height) {
                if (maze[nidx] == 0 && !visited[nidx]) {
                    visited[nidx] = true;
                    parent[nidx] = curr;
                    queue[tail++] = nidx;
                }
            }
        }
    }
    if (found) reconstruct_path(parent, start_idx, end_idx, path_output, path_length);
    free(visited); free(parent); free(queue);
}

void solve_maze_dfs(int* maze, int width, int height, int start_x, int start_y, int end_x, int end_y, int* path_output, int* path_length, int* explored_output, int* nodes_explored) {
    int total_cells = width * height;
    int start_idx = start_y * width + start_x;
    int end_idx = end_y * width + end_x;
    
    bool* visited = (bool*)calloc(total_cells, sizeof(bool));
    int* parent = (int*)malloc(total_cells * sizeof(int));
    for (int i = 0; i < total_cells; i++) parent[i] = -1;
    
    int* stack = (int*)malloc(total_cells * sizeof(int));
    int top = 0;
    
    stack[top++] = start_idx;
    visited[start_idx] = true;
    
    *nodes_explored = 0;
    *path_length = 0;
    bool found = false;
    
    while (top > 0) {
        int curr = stack[--top];
        explored_output[(*nodes_explored)++] = curr;
        
        if (curr == end_idx) {
            found = true;
            break;
        }
        
        int cx = curr % width;
        int cy = curr / width;
        
        for (int i = 0; i < 4; i++) {
            int nx = cx + dx[i];
            int ny = cy + dy[i];
            int nidx = ny * width + nx;
            if (nx >= 0 && nx < width && ny >= 0 && ny < height) {
                if (maze[nidx] == 0 && !visited[nidx]) {
                    visited[nidx] = true;
                    parent[nidx] = curr;
                    stack[top++] = nidx;
                }
            }
        }
    }
    if (found) reconstruct_path(parent, start_idx, end_idx, path_output, path_length);
    free(visited); free(parent); free(stack);
}

int main() {
    int mode, width, height, start_x, start_y, end_x, end_y;
    if (scanf("%d %d %d %d %d %d %d", &mode, &width, &height, &start_x, &start_y, &end_x, &end_y) != 7) return 1;
    
    int total = width * height;
    int* maze = (int*)malloc(total * sizeof(int));
    for (int i = 0; i < total; i++) {
        scanf("%d", &maze[i]);
    }
    
    int* path_output = (int*)malloc(total * sizeof(int));
    int* explored_output = (int*)malloc(total * sizeof(int));
    int path_length = 0, nodes_explored = 0;
    
    if (mode == 0) {
        solve_maze_bfs(maze, width, height, start_x, start_y, end_x, end_y, path_output, &path_length, explored_output, &nodes_explored);
    } else {
        solve_maze_dfs(maze, width, height, start_x, start_y, end_x, end_y, path_output, &path_length, explored_output, &nodes_explored);
    }
    
    printf("%d %d\n", path_length, nodes_explored);
    for (int i = 0; i < nodes_explored; i++) {
        printf("%d ", explored_output[i]);
    }
    printf("\n");
    for (int i = 0; i < path_length; i++) {
        printf("%d ", path_output[i]);
    }
    printf("\n");
    
    free(maze); free(path_output); free(explored_output);
    return 0;
}
