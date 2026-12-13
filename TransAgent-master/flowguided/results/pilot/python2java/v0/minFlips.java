import java.util.List;
    public static int minFlips(List<List<Integer>> grid) {
        int diffRow = 0;
        for (List<Integer> row : grid) {
            for (int j = 0; j < row.size() / 2; j++) {
                if (!row.get(j).equals(row.get(row.size() - 1 - j))) {
                    diffRow += 1;
                }
           }
        }
        int diffCol = 0;
        for (int col = 0; col < grid.get(0).size(); col++) {
            for (int i = 0; i < grid.size() / 2; i++) {
                if (!grid.get(i).get(col).equals(grid.get(grid.size() - 1 - i).get(col))) {
                    diffCol += 1;
                }
            }
        }
        return Math.min(diffRow, diffCol);
    }
