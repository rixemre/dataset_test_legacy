import java.lang.Math;
    static int minimumPushes2(String word) {
        int k = (int) Math.floor(word.length() / 8.0);
        int rem = word.length() % 8;
        return (k * 4 + rem) * (k + 1);
    }
