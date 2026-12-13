import java.util.ArrayList;
import java.util.List;
    static int countSubmatrices(List<List<Integer>> grid, int k) {
        int ans = 0, m = grid.size(), n = grid.get(0).size();
        List<List<Integer>> sum = new ArrayList<>();
        for(int i = 0; i <= m; i++) {
            List<Integer> row = new ArrayList<>();
            for(int j = 0; j <= n; j++) {
                row.add(0);
            }
            sum.add(row);
        }
        
        for (int i = 0; i < m; i++) {
            for (int j = 0; j < n; j++) {
                
                sum.get(i + 1).set(j + 1, sum.get(i + 1).get(j) + sum.get(i).get(j + 1) - sum.get(i).get(j) + grid.get(i).get(j));
                if(sum.get(i + 1).get(j + 1) <= k) {
                    ans++;
                }
            }
        }
        return ans;
    }
