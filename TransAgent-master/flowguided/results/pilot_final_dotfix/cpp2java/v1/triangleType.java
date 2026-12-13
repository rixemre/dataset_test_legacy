import java.util.Arrays;
import java.util.List;
    static String triangleType(List<Integer> nums) {
        
        nums.sort(Integer::compareTo);
        int x = nums.get(0), y = nums.get(1), z = nums.get(2);

        
        if (x + y <= z) { 
            
            return "none";
        }

        
        if (x == z) { 
            
            return "equilateral";
        }

        
        if (x == y || y == z) {
            
            return "isosceles";
        }

        
        return "scalene";
    }
