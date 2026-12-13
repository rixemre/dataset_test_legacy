import java.util.List;
    static int minFlips(List<List<Integer>> grid) {
        int diff_row = 0;
        
        for (List<Integer> row : grid) {
            
            for (int j = 0; j < row.size() / 2; j++) {
                
                if (!row.get(j).equals(row.get(row.size() - 1 - j))) {
                    
                    diff_row++;
                }
            }
        }

        int diff_col = 0;
        
        for (List<Integer> col : grid.stream().map(i -> i.get(0)).toList()) {
            
            for (int i = 0; i < grid.size() / 2; i++) {
                
                if (!col.equals(grid.get(grid.size() - 1 - i).get(0))) {
                    
                    diff_col++;
               }
                }
            }
        }
