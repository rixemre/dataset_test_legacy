import java.util.List;
    static int numberOfEmployeesWhoMetTarget(List<Integer> hours, int target) {
        int ans = 0;
        
        for (int i = 0; i < hours.size(); i++) {
            
            
            if (hours.get(i) >= target) {
                
                ans++;
            }
            
        }
        
        return ans;
    }
