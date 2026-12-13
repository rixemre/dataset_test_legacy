import java.util.List;
    static int maximumRows(List<List<Integer>> matrix, int numSelect) {
        int m = matrix.size();
        int n = matrix.get(0).size();
        int[] mask = new int[m];
        for (int i = 0; i < m; i++) {
            for (int j = 0; j < n; j++){
                mask[i] += matrix.get(i).get(j) << (n - j - 1);
            }
        }
        int res = 0;
        int cur = 0;
        int limit = 1 << n;
        while ((++cur) < limit) {
            if (Integer.bitCount(cur) != numSelect) {
                continue;
            }
            int t = 0;
            for (int j = 0; j < m; j++) {
                if ((mask[j] & cur) == mask[j]) {
                    ++t;
                }
            }
            res = Math.max(res, t);
        }
        return res;
    }
