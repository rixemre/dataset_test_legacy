import java.util.*;
    static boolean checkValidGrid(int[][] grid) {
        
        if (grid[0][0] != 0) {
            return false;
        }
        
        int n = grid.length;
        
        List<List<Integer>> indices = new ArrayList<>();
        for (int i = 0; i < n * n; i++) {
            indices.add(new ArrayList<>());
        }
        
        for (int i = 0; i < n; i++) {
            
            for (int j = 0; j < n; j++) {
                
                indices.get(grid[i][j]).add(i);
                indices.get(grid[i][j]).add(j);
            }
        }
        
        for (int i = 1; i < n * n; i++) {
            
            int dx = Math.abs(indices.get(i).get(0) - indices.get(i - 1).get(0));
            int dy = Math.abs(indices.get(i).get(1) - indices.get(i - 1).get(1));
            
            if (dx * dy != 2) {
                return false;
            }
        }
        
        return true;
    }
