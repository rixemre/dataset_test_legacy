import java.util.ArrayList;
import java.util.List;
    static List<Integer> divisibilityArray(String word, int m) {
        List<Integer> res = new ArrayList<>();
        long cur = 0;
        
        for (char c : word.toCharArray()) {
            
            cur = (cur * 10 + (c - '0')) % m;
            
            res.add(cur == 0 ? 1 : 0);
        }
        
        return res;
    }
