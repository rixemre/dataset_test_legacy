import java.util.List;
    public static int minimumLevels(List<Integer> possible) {
        int s = (sum(possible) * 2) - possible.size();
        int pre = 0;
        for (int i = 0; i < possible.size() - 1; i++) {
            pre += (possible.get(i) == 1) ? 2 : -2;
            if (pre > s) {
                return i + 1;
            }
        }
        return -1;
    }
