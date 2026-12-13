import java.util.ArrayList;
import java.util.List;
static List<Integer> resultArray(List<Integer> nums) {
    
    List<Integer> a = new ArrayList<>();
    a.add(nums.get(0));
    List<Integer> b = new ArrayList<>();
    b.add(nums.get(1));

    
    for (int i = 2; i < nums.size(); i++) {
        
        if (a.get(a.size() - 1) > b.get(b.size() - 1)) {
            a.add(nums.get(i));
        } else {
            b.add(nums.get(i));
        }
    }

    
    a.addAll(b);
    return a;
}
