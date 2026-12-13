import java.util.*;
    static int addMinimum(String word) {
        
        int n = word.length();
        ArrayList<Integer> d = new ArrayList<>(Collections.nCopies(n + 1, 0));

        
        for (int i = 1; i <= n; i++) {
            
            d.set(i, d.get(i - 1) + 2);

            
            if (i > 1 && word.charAt(i - 1) > word.charAt(i - 2)) {
                
                d.set(i, d.get(i - 1) - 1);
            }
        }

        
        return d.get(n);
    }
