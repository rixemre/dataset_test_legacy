import java.util.List;
import java.util.ArrayList;
    static int scoreOfString(String s) {
        List<Integer> ords = new ArrayList<>();
        for (char c : s.toCharArray()) {
            ords.add((int) c);
        }
        int sum = 0;
        for (int i = 0; i < ords.size() - 1; i++) {
            sum += Math.abs(ords.get(i) - ords.get(i + 1));
        }
        
        return sum;
    }
