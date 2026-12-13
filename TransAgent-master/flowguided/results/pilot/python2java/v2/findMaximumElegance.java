import java.util.*;
    static int findMaximumElegance(List<List<Integer>> items, int k) {
        
        items.sort(Comparator.comparingInt(item -> -item.get(0)));
        Set<Integer> categorySet = new HashSet<>();
        int res = 0, profit = 0;
        Stack<Integer> st = new Stack<>();
        
        for (int i = 0; i < items.size(); i++) {
            List<Integer> item = items.get(i);
            
            if (i < k) {
                
                profit += item.get(0);
                
                if (categorySet.contains(item.get(1))) {
                    
                    st.push(item.get(0));
                } else {
                    
                    categorySet.add(item.get(1));
                }
            } else if (!categorySet.contains(item.get(1)) && !st.isEmpty()) {
                
                profit += item.get(0) - st.pop();
                categorySet.add(item.get(1));
            }
            
            res = Math.max(res, profit + categorySet.size() * categorySet.size());
        }
        
        return res;
    }
