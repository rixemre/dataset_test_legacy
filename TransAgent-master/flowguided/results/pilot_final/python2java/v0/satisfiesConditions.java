import java.util.List;
    public static boolean satisfiesConditions(List<List<Integer>> grid) {
        for (int i = 0; i < grid.size(); i++) {
            List<Integer> row = grid.get(i);
            for (int j = 0; j < row.size(); j++) {
                int x = row.get(j);
                if (j > 0 && x == row.get(j - 1)) {
                    return false;
                }
                if (i > 0 && x == grid.get(i - 1).get(j)) {
                    return false;
                }
            }
        }
        return true;
    }
