import java.lang.Math;
static int countDigits(int num) {
        int t = num, res = 0;
        while (t != 0) {
            if (num % (t % 10) == 0) {
                res += 1;
            }
            t /= 10;
        }
        return res;
    }
