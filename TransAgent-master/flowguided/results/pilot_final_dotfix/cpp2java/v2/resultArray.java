import java.util.ArrayList;
import java.util.List;
    static List<Integer> resultArray(int[] nums) {
        List<Integer> a = new ArrayList<>();
        a.add(nums[0]);
        List<Integer> b = new ArrayList<>();
        b.add(nums[1]);
        
        for (int i = 2; i < nums.length; i++) {
            
            if (a.get(a.size() - 1) > b.get(b.size() - 1)) {
                a.add(nums[i]);
            } else {
                b.add(nums[i]);
            }
        }
        a.addAll(b);
        
        return a;
    }
