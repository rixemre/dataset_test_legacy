import java.util.List;
import java.util.ArrayList;
import java.lang.Math;
    static int maximumRows(List<List<Integer>> matrix, int numSelect) {
        int m = matrix.size();
        int n = matrix.get(0).size();
        List<Integer> mask = new ArrayList<>();
        for (int i = 0; i < m; i++) {
            int sum = 0;
            for (int j = 0; j < n; j++){
                sum += matrix.get(i).get(j) * (int)Math.pow(2, n - j - 1);
            }
            mask.add(sum);
        }
        int res = 0;
        int cur = 0;
        int limit = (int)Math.pow(2, n);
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
