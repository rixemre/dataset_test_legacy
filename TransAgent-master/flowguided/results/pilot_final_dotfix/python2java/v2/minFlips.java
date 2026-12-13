import java.util.List;
    static int minFlips(int[][] grid) {
        int diff_row = 0;
        
        for (int[] row : grid) {
            
            for (int j = 0; j < row.length / 2; j++) {
                
                if (row[j] != row[row.length - 1 - j]) {
                    
                    diff_row++;
                }
            }
        }

        int diff_col = 0;
        
        for (int col : grid[0]) {
            
            for (int i = 0; i < grid.length / 2; i++) {
                
                if (col != grid[grid.length - 1 - i][0]) {
                    
                    diff_col++;
                }
            }
        }

        
        return Math.min(diff_row, diff_col);
    }
