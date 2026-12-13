import java.util.ArrayList;
import java.util.List;
    static int scoreOfString(String s) {
        int sum = 0;
        List<Integer> ords = new ArrayList<>();
        for (char c : s.toCharArray()) {
            ords.add((int) c);
        }
        for (int i = 0; i < ords.size() - 1; i++) {
            sum += Math.abs(ords.get(i) - ords.get(i + 1));
        }
        return sum;
    }
