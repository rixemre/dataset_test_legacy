import java.util.List;
import java.util.ArrayList;
import java.lang.Math;
    static int maximumRows(List<List<Integer>> matrix, int numSelect) {
        int m = matrix.size();
        int n = matrix.get(0).size();
        List<Integer> mask = new ArrayList<>();
        
        for (int i = 0; i < m; i++) {
            int mask_i = 0;
            for (int j = 0; j < n; j++){
                mask_i += matrix.get(i).get(j) << (n - j - 1);
            }
            mask.add(mask_i);
        }
        int res = 0;
        int cur = 0;
        int limit = (1 << n);
        
        while ((++cur) < limit) {
            if (Integer.bitCount(cur) != numSelect) {
                continue;
            }
            int t = 0;
            
            for (int j = 0; j < m; j++) {
                if ((mask.get(j) & cur) == mask.get(j)) {
                    ++t;
                }
            }
            res = Math.max(res, t);
        }
        return res;
    }
