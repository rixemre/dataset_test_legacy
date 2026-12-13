import java.util.Arrays;
import java.util.Comparator;
    static int minRectanglesToCoverPoints(int[][] points, int w) {
        
        Arrays.sort(points, Comparator.comparingInt(p -> p[0]));
        int ans = 0;
        int x2 = -1;
        
        for (int[] point : points) {
            int x = point[0];
            
            if (x > x2) {
                
                ans += 1;
                x2 = x + w;
            }
        }
        
        return ans;
    }
