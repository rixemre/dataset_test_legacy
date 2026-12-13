import java.util.List;
    static boolean satisfiesConditions(int[][] grid) {
        
        for (int i = 0; i < grid.length; i++) {
            int[] row = grid[i];
            
            for (int j = 0; j < row.length; j++) {
                int x = row[j];
                
                if ((j > 0 && x == row[j - 1]) || (i > 0 && x == grid[i - 1][j])) {
                    
                    return false;
                }
            }
        }
        
        return true;
    }
