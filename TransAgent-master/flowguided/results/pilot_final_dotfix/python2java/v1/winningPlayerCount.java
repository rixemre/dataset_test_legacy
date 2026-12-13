import java.util.List;
    static int winningPlayerCount(int n, List<List<Integer>> pick) {
        int[][] cnts = new int[n][11];
        
        for (List<Integer> xy : pick) {
            
            int x = xy.get(0);
            int y = xy.get(1);
            
            cnts[x][y] += 1;
        }
        
        int ans = 0;
        
        for (int i = 0; i < cnts.length; i++) {
            
            if (cnts[i].length > 0 && cnts[i][0] > i) {
                
                ans += 1;
            }
        }
        
        return ans;
    }
