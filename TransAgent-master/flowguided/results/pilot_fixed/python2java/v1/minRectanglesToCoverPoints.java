import java.util.*;
    static int minRectanglesToCoverPoints(List<List<Integer>> points, int w) {
        
        points.sort(Comparator.comparingInt(p -> p.get(0)));
        int ans = 0;
        int x2 = -1;

        
        for (List<Integer> point : points) {
            int x = point.get(0);

            
            if (x > x2) {
                
                ans += 1;
                x2 = x + w;
            }
        }

        
        return ans;
    }
