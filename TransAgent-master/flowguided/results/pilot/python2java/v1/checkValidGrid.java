import java.util.List;
    static boolean checkValidGrid(List<List<Integer>> grid) {
        
        if (grid.get(0).get(0) != 0) {
            return false;
        }
        
        int n = grid.size();
        int[][] indices = new int[n * n][2];
        
        for (int i = 0; i < n; i++) {
            for (int j = 0; j < n; j++) {
                indices[grid.get(i).get(j)][0] = i;
                indices[grid.get(i).get(j)][1] = j;
            }
        }
        
        for (int i = 1; i < n * n; i++) {
            
            int dx = Math.abs(indices[i][0] - indices[i - 1][0]);
            int dy = Math.abs(indices[i][1] - indices[i - 1][1]);
            
            if (dx * dy != 2) {
                return false;
            }
        }
        
        return true;
    }
