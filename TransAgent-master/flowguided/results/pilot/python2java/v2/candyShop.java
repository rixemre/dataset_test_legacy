```import java.util.*;
    static int candyShop(int n, int[] candies) {
        
        Set<Integer> s = new HashSet<>();
        for (int el : candies) {
            s.add(el);
        }

        
        Map<Integer, Integer> t = new HashMap<>();
        int l = 0;
        int p = 0;
        int ans = Integer.MAX_VALUE;

        
        for (int el : candies) {
            
            p += el;
            updateMap(t, el);

            
            while (t.size() == s.size()) {
                
                ans = Math.min(ans, p);

                
                int val = candies[l];
                if (t.get(val) == 1) {
                    t.remove(val);
                } else {
                    t.put(val, t.get(val) - 1);
                }
                p -= val;

                
                l += 1;
            }
        }

        
        return ans;
    }
