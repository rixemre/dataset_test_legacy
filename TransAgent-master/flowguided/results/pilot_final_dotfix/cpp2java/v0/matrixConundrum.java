import java.util.*;
    static boolean matrixConundrum(int n, int m, String[] mat) {
        String play = "play";
        int fnd = 0;
        for (int i = 0; i < m; ++i) {
            boolean check = false;
            for (int j = 0; j < n; ++j) {
                if (mat[j].charAt(i) == play.charAt(fnd)) {
                    check = true;
                }
            }
            if (check) {
                ++fnd;
                if (fnd == 4) {
                    break;
                }
            }
        }
        if (fnd == 4)
            return true;
        return false;
    }
