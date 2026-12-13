import java.util.*;
    static int candyShop(int n, int[] candies) {
        
        Set<Integer> s = new HashSet<>();
        
        Map<Integer, Integer> t = new HashMap<>();
        int l = 0;
        int p = 0;
        int ans = Integer.MAX_VALUE;
        
        for (int el : candies) {
            
            p += el;
            t.put(el, t.getOrDefault(el, 0) + 1);
            
            while (t.size() == s.size()) {
                
                ans = Math.min(ans, p);
                
                t.put(candies[l], t.get(candies[l]) - 1);
                p -= candies[l];
                
                if (t.get(candies[l]) == 0) {
                    t.remove(candies[l]);
                }
                
                l += 1;
            }
        }
        
        return ans;
    }
