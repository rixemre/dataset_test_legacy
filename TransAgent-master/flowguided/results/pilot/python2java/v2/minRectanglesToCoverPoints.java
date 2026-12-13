import java.util.Arrays;
import java.util.Comparator;
    static int minRectanglesToCoverPoints(int[][] points, int w) {
        
        Arrays.sort(points, Comparator.comparingInt(p -> p[0]));
        int ans = 0;
        int x2 = -1;
        
        for (int[] point : points) {
            
            if (point[0] > x2) {
                
                ans++;
                x2 = point[0] + w;
            }
        }
        
        return ans;
    }
