import java.util.List;
    static boolean carPooling(List<List<Integer>> trips, int capacity) {
        
        int to_max = 0;
        for (List<Integer> trip : trips) {
            to_max = Math.max(to_max, trip.get(2));
        }

        
        int[] diff = new int[to_max + 1];

        
        for (List<Integer> trip : trips) {
            
            diff[trip.get(1)] += trip.get(0);
            
            diff[trip.get(2)] -= trip.get(0);
        }

        
        int count = 0;

        
        for (int i = 0; i <= to_max; i++) {
            
            count += diff[i];
            
            if (count > capacity) {
                
                return false;
            }
        }

        
        return true;
    }
