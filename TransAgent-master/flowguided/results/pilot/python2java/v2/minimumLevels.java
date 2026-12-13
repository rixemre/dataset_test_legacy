import java.util.List;
    static int minimumLevels(List<Integer> possible) {
        
        int s = (2 * possible.stream().reduce(0, Integer::sum)) - possible.size();
        int pre = 0;
        
        for (int i = 0; i < possible.size() - 1; i++) {
            
            pre += (possible.get(i) == 1) ? 2 : -2;
            
            if (pre > s) {
                
                return i + 1;
            }
        }
        
        return -1;
    }
