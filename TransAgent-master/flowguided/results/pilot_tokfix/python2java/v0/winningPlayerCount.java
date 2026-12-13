```import java.util.List;
    public static int winningPlayerCount(int n, List<List<Integer>> pick) {
        int[][] cnts = new int[n][11];
        for (List<Integer> pair : pick) {
            int x = pair.get(0);
            int y = pair.get(1);
            cnts[x][y] += 1;
        }
        int ans = 0;
        for (int i = 0; i < cnts.length; i++) {
            if (anyGreaterThan(cnts[i], i)) {
                ans += 1;
            }
        }
        return ans;
    }
