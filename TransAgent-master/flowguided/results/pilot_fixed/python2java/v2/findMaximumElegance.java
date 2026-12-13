import java.util.*;
    static int findMaximumElegance(int[][] items, int k) {
        
        Arrays.sort(items, (a, b) -> b[0] - a[0]);
        Set<Integer> categorySet = new HashSet<>();
        int res = 0, profit = 0;
        Stack<Integer> st = new Stack<>();
        
        for (int i = 0; i < items.length; i++) {
            
            if (i < k) {
                
                profit += items[i][0];
                
                if (!categorySet.contains(items[i][1])) {
                    
                    st.push(items[i][0]);
                }
                
                categorySet.add(items[i][1]);
            }
            
            else if (!categorySet.contains(items[i][1]) && !st.isEmpty()) {
                
                profit += items[i][0] - st.pop();
                categorySet.add(items[i][1]);
            }
            
            res = Math.max(res, profit + categorySet.size() * categorySet.size());
        }
        
        return res;
    }
