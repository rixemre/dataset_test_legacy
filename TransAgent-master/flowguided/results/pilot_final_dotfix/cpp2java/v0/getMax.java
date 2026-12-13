import java.util.*;
    static int getMax(int x) {
        boolean flag = false;
        int prev = -1;
        int cnt = 0;
        for (int i = 30; i >= 0; i--) {
            if (cnt >= 2)
                break;
            if (flag == false && ((x >> i) & 1) > 0) {
                flag = true;
                continue;
            }
            if (flag) {
                if (((x >> i) & 1) == 0 && prev == -1) {
                    prev = i;
                    x |= (1 << i);
                    cnt++;
                }
                if (((x >> i) & 1) == 0 && prev - i > 1) {
                    x |= (1 << i);
                    cnt++;
                }
            }
        }
        return x;
    }
